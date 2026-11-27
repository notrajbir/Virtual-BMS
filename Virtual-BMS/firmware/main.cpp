#include <iostream>
#include <fstream>
#include <iomanip>
#include <string>
#include <algorithm>
#include <cmath>

using namespace std;

const int NUM_CELLS = 4;

const double CAPACITY_AH = 2.5;
const double MAX_CELL_VOLTAGE = 4.2;
const double MIN_CELL_VOLTAGE = 3.0;
const double MAX_TEMPERATURE = 60.0;
const double MAX_CURRENT = 5.0;
const double MAX_IMBALANCE = 0.05;

struct Cell {
    double soc = 80.0;
    double voltage = 0.0;
    double temperature = 25.0;
    double resistance = 0.045;
    double capacity = CAPACITY_AH;
};

class BatteryModel {
public:
    Cell cells[NUM_CELLS];

    double packCurrent = 0.0;
BatteryModel() {
    // Different starting SOC values
    cells[0].soc = 80.0;
    cells[1].soc = 79.0;
    cells[2].soc = 81.0;
    cells[3].soc = 72.0;

    // Slight differences in cell capacity (Ah)
    cells[0].capacity = 2.50;
    cells[1].capacity = 2.45;
    cells[2].capacity = 2.55;
    cells[3].capacity = 2.40;

    // Slight differences in internal resistance (ohms)
    cells[0].resistance = 0.045;
    cells[1].resistance = 0.047;
    cells[2].resistance = 0.043;
    cells[3].resistance = 0.050;
}
    double getOpenCircuitVoltage(double soc) {
        
        if (soc <= 0) return 3.0;
        if (soc < 10)
            return 3.0 + soc * 0.03;
        if (soc < 90)
            return 3.3 + (soc - 10) * 0.00875;
        return 4.0 + (soc - 90) * 0.02;
    }

    void update(double current, double dt) {
        packCurrent = current;

        for (int i = 0; i < NUM_CELLS; i++) {

            Cell &cell = cells[i];

            // Coulomb counting
            cell.soc -=
                (current * dt) /
                (cell.capacity * 3600.0) * 100.0;

            cell.soc = (cell.soc < 0.0) ? 0.0 : (cell.soc > 100.0) ? 100.0 : cell.soc;

            // Simple cell voltage model
            double ocv = getOpenCircuitVoltage(cell.soc);

            cell.voltage =
                ocv - current * cell.resistance;

            // Simple illustrative thermal model
            double heating =
                current * current * cell.resistance * 0.02;

            double cooling =
                (cell.temperature - 25.0) * 0.002;

            cell.temperature += (heating - cooling) * dt;

        }
    }

    double getPackVoltage() {
        double total = 0.0;

        for (int i = 0; i < NUM_CELLS; i++) {
            total += cells[i].voltage;
        }

        return total;
    }

    double getSOC() {
        double total = 0.0;

        for (int i = 0; i < NUM_CELLS; i++) {
            total += cells[i].soc;
        }

        return total / NUM_CELLS;
    }

    double getMaxTemperature() {
        double maximum = cells[0].temperature;

        for (int i = 1; i < NUM_CELLS; i++) {
            maximum = max(maximum, cells[i].temperature);
        }

        return maximum;
    }

    double getCellImbalance() {
        double minimum = cells[0].voltage;
        double maximum = cells[0].voltage;

        for (int i = 1; i < NUM_CELLS; i++) {
            minimum = min(minimum, cells[i].voltage);
            maximum = max(maximum, cells[i].voltage);
        }

        return maximum - minimum;
    }
};
struct SensorReadings {
    double cellVoltage[NUM_CELLS];
    double cellTemperature[NUM_CELLS];
    double current;
    string scenario;
};
class FaultInjector {
public:
    void apply(int time, BatteryModel &battery,
               SensorReadings &s) {

        // Start with actual simulated battery readings
        s.current = battery.packCurrent;
        s.scenario = "NORMAL";

        for (int i = 0; i < NUM_CELLS; i++) {
            s.cellVoltage[i] = battery.cells[i].voltage;
            s.cellTemperature[i] = battery.cells[i].temperature;
        }

        // Test 1: Undervoltage
        if (time >= 120 && time < 180) {
            s.cellVoltage[0] = 2.80;
            s.scenario = "UNDERVOLTAGE_TEST";
        }

        // Test 2: Overvoltage
        else if (time >= 180 && time < 240) {
            s.cellVoltage[1] = 4.25;
            s.scenario = "OVERVOLTAGE_TEST";
        }

        // Test 3: Overcurrent
        else if (time >= 240 && time < 300) {
            s.current = 6.0;
            s.scenario = "OVERCURRENT_TEST";
        }

        // Test 4: Overtemperature
        else if (time >= 300 && time < 360) {
            s.cellTemperature[2] = 65.0;
            s.scenario = "OVERTEMPERATURE_TEST";
        }

        // Test 5: Cell imbalance
        else if (time >= 360 && time < 420) {
            s.cellVoltage[3] -= 0.15;
            s.scenario = "CELL_IMBALANCE_TEST";
        }
    }
};
class BMS {
public:

    string checkFaults(SensorReadings &s) {

        string faults = "";

        for (int i = 0; i < NUM_CELLS; i++) {

            if (s.cellVoltage[i] < MIN_CELL_VOLTAGE) {
                faults += "UNDERVOLTAGE;";
            }

            if (s.cellVoltage[i] > MAX_CELL_VOLTAGE) {
                faults += "OVERVOLTAGE;";
            }
        }

        if (abs(s.current) > MAX_CURRENT) {
            faults += "OVERCURRENT;";
        }

        double maxTemp = s.cellTemperature[0];
        double minVoltage = s.cellVoltage[0];
        double maxVoltage = s.cellVoltage[0];

        for (int i = 1; i < NUM_CELLS; i++) {
            maxTemp = max(maxTemp, s.cellTemperature[i]);
            minVoltage = min(minVoltage, s.cellVoltage[i]);
            maxVoltage = max(maxVoltage, s.cellVoltage[i]);
        }

        if (maxTemp > MAX_TEMPERATURE) {
            faults += "OVERTEMPERATURE;";
        }

        if ((maxVoltage - minVoltage) > MAX_IMBALANCE) {
            faults += "CELL_IMBALANCE;";
        }

        if (faults.empty()) {
            return "NORMAL";
        }

        return faults;
    }
};

int main() {

    BatteryModel battery;
    BMS bms;
    FaultInjector injector;
SensorReadings readings;
    FaultInjector faultInjector;

    ofstream file("data/bms_log.csv");

    if (!file.is_open()) {
        cerr << "Could not open data/bms_log.csv\n";
        return 1;
    }

   file << "time,current,pack_voltage,soc,"
     << "cell1_v,cell2_v,cell3_v,cell4_v,"
     << "temp1,temp2,temp3,temp4,"
     << "imbalance,scenario,fault\n";

    const double DT = 1.0;
    const int TOTAL_TIME = 600;

    cout << "Virtual BMS Started\n";

    for (int t = 0; t <= TOTAL_TIME; t++) {

        double current;

        // 0-240 seconds: discharge
        if (t < 240) {
            current = 1.5;
        }

        // 240-360 seconds: idle
        else if (t < 360) {
            current = 0.0;
        }

        // 360-600 seconds: charging
        else {
            current = -1.0;
        }

        battery.update(current, DT);

injector.apply(t, battery, readings);

string fault = bms.checkFaults(readings);

        file << fixed << setprecision(3);

        file << t << ","
             << current << ","
             << battery.getPackVoltage() << ","
             << battery.getSOC() << ",";

        for (int i = 0; i < NUM_CELLS; i++) {
            file << battery.cells[i].voltage << ",";
        }

        for (int i = 0; i < NUM_CELLS; i++) {
    file << readings.cellTemperature[i] << ",";
}

        
double minV = readings.cellVoltage[0];
double maxV = readings.cellVoltage[0];

for (int i = 1; i < NUM_CELLS; i++) {
    minV = min(minV, readings.cellVoltage[i]);
    maxV = max(maxV, readings.cellVoltage[i]);
}

file << (maxV - minV) << ","
     << readings.scenario << ","
     << fault << "\n";
        if (t % 60 == 0) {
            cout << "Time: " << t
                 << "s | Pack: "
                 << battery.getPackVoltage()
                 << "V | SOC: "
                 << battery.getSOC()
                 << "% | Status: "
                 << fault << "\n";
        }
    }

    file.close();

    cout << "\nSimulation completed.\n";
    cout << "Data saved to data/bms_log.csv\n";

    return 0;
}
