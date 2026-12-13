# SMART SHADING SYSTEM FOR EFFICIENT ENERGY USAGE FOR BUILDINGS IN UAE

**An IoT-powered smart building solution for automated shading and real-time environmental monitoring.**

## 📌 About the Project

SMARTBUILD is an Internet of Things (IoT) project developed to make buildings smarter, more responsive, and energy-efficient.

The system monitors environmental conditions using sensors and automatically adjusts a motorised shading system (louver) according to the surrounding environment. It also collects and uploads sensor readings to the cloud, allowing users to monitor the building's environmental conditions through a web-based dashboard.

The project combines embedded systems, sensor technology, wireless communication, cloud data storage, and data visualisation.

## 🎯 Project Objectives

- Develop an automated smart shading system.
- Monitor temperature, rainfall, and light intensity.
- Adjust the louver angle according to environmental conditions.
- Provide rain protection through automatic louver adjustment.
- Transmit sensor readings wirelessly using an ESP32.
- Store and retrieve sensor data through ThingSpeak.
- Display real-time environmental information using Streamlit.

## ⚙️ System Features

### 1. Automatic Shading
The system uses environmental sensor readings to determine an appropriate louver angle. The servo motor adjusts the shading according to the programmed control logic.

### 2. Environmental Monitoring
The system collects data from:
- DHT11 – Measures temperature and humidity.
- Rain Sensor – Detects rainfall.
- Two LDR Sensors – Measure light intensity from two different positions.

### 3. Rain Protection
When rain is detected, the system moves the louver to its designated protective angle. Once the rain stops, automatic shading operation resumes.

### 4. Manual Control
An IR remote allows the user to manually adjust the louver angle or return the system to automatic operation.

### 5. IoT Communication
The Arduino Uno communicates with the ESP32 through serial communication. The ESP32 connects to Wi-Fi and uploads sensor readings to ThingSpeak.

### 6. Cloud-Based Dashboard
A Streamlit dashboard retrieves sensor readings from ThingSpeak and displays:
- Temperature
- Rain detection status
- Left LDR reading
- Right LDR reading
- Current louver angle
- Sensor reading history

### 7. Communication Indicator
A buzzer is used to help indicate communication between the Arduino Uno and ESP32, making it easier to identify communication issues during testing.

## 🧰 Hardware Components

| Component | Purpose |
|---|---|
| Arduino Uno | Main controller for sensors and servo |
| ESP32 | Wi-Fi and IoT communication |
| DHT11 Sensor | Temperature and humidity monitoring |
| Rain Sensor | Rain detection |
| 2 × LDR Sensors | Light intensity measurement |
| Servo Motor (SG90) | Controls the louver |
| IR Receiver and Remote | Manual louver adjustment |
| LCD with I2C | Displays system information |
| Buzzer | Communication indication |
| Resistors and Breadboard | Circuit connections |
| External 5V Supply | Servo motor power |

## 💻 Software and Technologies

| Technology | Usage |
|---|---|
| C++ (Arduino IDE) | Microcontroller programming |
| Python | Dashboard development |
| Streamlit | Web-based monitoring dashboard |
| Pandas | Sensor data processing |
| Requests | Communicating with ThingSpeak |
| ThingSpeak | Cloud data storage |
| Wi-Fi | Wireless communication |
| Serial Communication | Arduino–ESP32 communication |

## 🔄 How the System Works

1. The sensors collect environmental readings.
2. The Arduino Uno processes the readings.
3. The programmed control logic determines the appropriate louver position.
4. The servo motor adjusts the louver angle.
5. The Arduino sends sensor data to the ESP32 through serial communication.
6. The ESP32 connects to Wi-Fi and uploads the readings to ThingSpeak.
7. The Streamlit dashboard retrieves the latest data from ThingSpeak.
8. Users can monitor the environmental conditions and louver position through the dashboard.

## 🏗️ System Architecture

```text
       ENVIRONMENT
            |
            v
    +------------------+
    |   Sensors        |
    |                  |
    | DHT11            |
    | Rain Sensor      |
    | 2 x LDR          |
    +------------------+
            |
            v
    +------------------+
    |   Arduino Uno    |
    |                  |
    | Sensor Processing|
    | Control Logic    |
    +------------------+
            |
            v
    +------------------+
    |      ESP32       |
    |                  |
    | Wi-Fi Connection |
    | Data Transmission|
    +------------------+
            |
            v
    +------------------+
    |    ThingSpeak    |
    |   Cloud Storage  |
    +------------------+
            |
            v
    +------------------+
    | Streamlit        |
    | Dashboard        |
    |                  |
    | Data Monitoring  |
    +------------------+
```

## 📊 Dashboard

The Streamlit dashboard provides a simple interface for monitoring the building's environmental conditions.

It displays:
- Live temperature readings.
- Rain detection status.
- Light readings from both LDR sensors.
- Current louver angle.
- Historical sensor readings.

## 🚀 Running the Dashboard

### 1. Clone the repository

```bash
git clone https://github.com/YOUR-USERNAME/SMARTBUILD.git
```

### 2. Open the project folder

```bash
cd SMARTBUILD
```

### 3. Install the required Python libraries

```bash
pip install streamlit pandas requests streamlit-autorefresh
```

### 4. Configure ThingSpeak

Open the Streamlit Python file and enter your ThingSpeak sensor channel details and Read API Key.

Do not upload private API keys, Wi-Fi passwords, or other credentials to GitHub.

### 5. Run the dashboard

```bash
streamlit run app.py
```

The dashboard will open in your browser.

## 🔧 Challenges and Development

During development, we worked on integrating multiple hardware components and ensuring reliable communication between the Arduino Uno and ESP32.

Some of the challenges included:
- Establishing reliable serial communication between both microcontrollers.
- Managing power requirements for the servo motor.
- Troubleshooting sensor readings and circuit connections.
- Integrating ThingSpeak for cloud-based data transmission.
- Connecting the Streamlit dashboard to live sensor data.
- Testing the automatic shading and rain protection logic.

These challenges helped us understand practical IoT development, hardware integration, debugging, and system design.

## 🌱 Future Improvements

- Integrate additional environmental sensors.
- Improve the automatic shading algorithm.
- Add energy consumption monitoring.
- Introduce more advanced building automation features.
- Improve dashboard visualisation and historical data analysis.
- Explore predictive control using machine learning.

## 👥 Project Information

**Project Name:** SMARTBUILD  
**Project Type:** IoT and Smart Building Automation  
**Main Focus:** Automated Shading and Environmental Monitoring  
**Technologies:** Arduino, ESP32, Python, Streamlit, ThingSpeak
**VIDEO DEMO:** https://www.youtube.com/watch?v=HJ-Mox0uruE

---

**SMARTBUILD – Making buildings smarter through IoT and automation.**
