import tkinter as tk
import requests
import json
from tkinter import messagebox
from datetime import datetime

ESP32_URL = "http://192.168.0.10/"

class ESP32App:
    def __init__(self, root):
        self.root = root
        self.root.title("ESP32 Data Viewer")
        
        self.file_name = None
        self.saving_data = False
        self.save_interval = 2000  # Domyślnie 2 sekundy
        self.save_job = None  # Przechowuje identyfikator zaplanowanego zadania
        
        # Etykiety do wyświetlania danych z czujników
        self.label_dht_temperature = tk.Label(root, text="Temperatura DHT11: -- °C")
        self.label_dht_temperature.pack(pady=10)
        self.label_dht_humidity = tk.Label(root, text="Wilgotność DHT11: -- %")
        self.label_dht_humidity.pack(pady=10)
        self.label_bmp_temperature = tk.Label(root, text="Temperatura BMP388: -- °C")
        self.label_bmp_temperature.pack(pady=10)
        self.label_pressure = tk.Label(root, text="Ciśnienie BMP388: -- hPa")
        self.label_pressure.pack(pady=10)
        self.label_altitude = tk.Label(root, text="Wysokość BMP388: -- m")
        self.label_altitude.pack(pady=10)
        self.label_gps_altitude = tk.Label(root, text="Wysokość GPS: -- m")
        self.label_gps_altitude.pack(pady=10)
        self.label_latitude = tk.Label(root, text="Szerokość geograficzna: --")
        self.label_latitude.pack(pady=10)
        self.label_longitude = tk.Label(root, text="Długość geograficzna: --")
        self.label_longitude.pack(pady=10)
        self.label_timestamp = tk.Label(root, text="Czas: --")
        self.label_timestamp.pack(pady=10)
        self.label_battery_voltage = tk.Label(root, text="Napięcie baterii: -- V")
        self.label_battery_voltage.pack(pady=10)
        # Pole do ustawienia częstotliwości zapisu
        self.label_save_interval = tk.Label(root, text="Częstotliwość zapisu danych (sekundy):")
        self.label_save_interval.pack(pady=5)
        self.entry_save_interval = tk.Entry(root)
        self.entry_save_interval.insert(0, "2")  # Domyślnie 20 sekundy
        self.entry_save_interval.pack(pady=5)
        # Przycisk do zatwierdzania częstotliwości zapisu
        self.confirm_interval_button = tk.Button(root, text="Zatwierdź częstotliwość", command=self.confirm_save_interval)
        self.confirm_interval_button.pack(pady=5)
        # Przyciski do zarządzania zapisem i wymuszeniem zapisu
        self.save_button = tk.Button(root, text="Zapisuj dane", command=self.toggle_save_data)
        self.save_button.pack(pady=10)
        self.force_save_button = tk.Button(root, text="Zapisz dane teraz", command=self.force_save_data)
        self.force_save_button.pack(pady=10)
        # Przycisk ustawienia ciśnienia bazowego
        self.set_base_pressure_button = tk.Button(root, text="Ustaw ciśnienie względne BMP", command=self.set_base_pressure)
        self.set_base_pressure_button.pack(pady=10)
        # Rozpocznij aktualizację danych
        self.update_data()

    def generate_file_name(self):
        # Generuje nazwę pliku na podstawie aktualnej daty i czasu
        now = datetime.now()
        file_name = now.strftime("esp32_data_%Y-%m-%d_%H-%M-%S.txt")
        return file_name

    def toggle_save_data(self):
        # Włącza lub wyłącza zapis danych
        self.saving_data = not self.saving_data
        if self.saving_data:
            self.file_name = self.generate_file_name()
            self.save_button.config(text="Przestań zapisywać")
            self.start_saving()  # Rozpocznij zapis natychmiast po włączeniu
        else:
            self.file_name = None
            self.save_button.config(text="Zapisuj dane")
            if self.save_job:
                self.root.after_cancel(self.save_job)  # Anuluj zaplanowany zapis

    def confirm_save_interval(self):
        # Zatwierdza częstotliwość zapisu na podstawie wpisu użytkownika i aktywuje zmianę od razu
        try:
            self.save_interval = int(self.entry_save_interval.get()) * 1000  # Przelicz na milisekundy
            messagebox.showinfo("Sukces", f"Częstotliwość zapisu ustawiona na {self.save_interval / 1000} sekund")

            if self.saving_data:
                if self.save_job:
                    self.root.after_cancel(self.save_job)  # Anuluj poprzednie zaplanowane zadanie
                self.start_saving()  # Rozpocznij od nowa z nowym interwałem

        except ValueError:
            messagebox.showerror("Błąd", "Nieprawidłowy format częstotliwości zapisu.")

    def set_base_pressure(self):
        # Ustawia ciśnienie bazowe przez wysłanie żądania do ESP32
        try:
            response = requests.get(f"{ESP32_URL}set_base_pressure")
            response.raise_for_status()
            messagebox.showinfo("Sukces", "Ciśnienie bazowe zostało ustawione.")
        except requests.RequestException as e:
            messagebox.showerror("Błąd", f"Błąd ustawiania ciśnienia bazowego: {e}")

    def update_data(self):
        # Pobiera dane z ESP32 i aktualizuje wyświetlane informacje
        try:
            response = requests.get(ESP32_URL)
            response.raise_for_status()
            data = response.json()

            # Wyciąga i aktualizuje wartości wyświetlane
            dht_temperature = f"{data['dht_temperature']:.2f}"
            dht_humidity = f"{data['dht_humidity']:.2f}"
            bmp_temperature = f"{data['bmp_temperature']:.2f}"
            pressure = f"{data['bmp_pressure']:.2f}"
            bmp_altitude = f"{data['bmp_altitude']:.2f}"
            gps_altitude = f"{data['gps_altitude']:.2f}"
            latitude = f"{data['latitude']:.6f}"
            longitude = f"{data['longitude']:.6f}"
            timestamp = data['timestamp']
            battery_voltage = f"{data['battery_voltage']:.2f}"

            # Ustawia kolor dla statusów
            dht_color = "green" if data['dht_status'] else "red"
            bmp_color = "green" if data['bmp_status'] else "red"
            gps_color = "green" if data['gps_status'] else "red"
            
            # Aktualizuje interfejs z nowymi danymi
            self.label_dht_temperature.config(text=f"Temperatura DHT11: {dht_temperature} °C", fg=dht_color)
            self.label_dht_humidity.config(text=f"Wilgotność DHT11: {dht_humidity} %", fg=dht_color)
            self.label_bmp_temperature.config(text=f"Temperatura BMP388: {bmp_temperature} °C", fg=bmp_color)
            self.label_pressure.config(text=f"Ciśnienie BMP388: {pressure} hPa", fg=bmp_color)
            self.label_altitude.config(text=f"Wysokość BMP388: {bmp_altitude} m", fg=bmp_color)
            self.label_gps_altitude.config(text=f"Wysokość GPS: {gps_altitude} m", fg=gps_color)
            self.label_latitude.config(text=f"Szerokość geograficzna: {latitude}", fg=gps_color)
            self.label_longitude.config(text=f"Długość geograficzna: {longitude}", fg=gps_color)
            self.label_timestamp.config(text=f"Czas: {timestamp}")
            self.label_battery_voltage.config(text=f"Napięcie baterii: {battery_voltage} V")

        except requests.RequestException as e:
            messagebox.showerror("Błąd", f"Błąd pobierania danych: {e}")
        
        # Ustawia kolejną aktualizację za 2 sekundy
        self.root.after(2000, self.update_data)

    def save_to_file(self, dht_temperature, dht_humidity, bmp_temperature, pressure, bmp_altitude, gps_altitude, latitude, longitude, timestamp):

        with open(self.file_name, "a") as file:
            file.write(f"{dht_temperature} ; {dht_humidity} ; {bmp_temperature} ; {pressure} ; {bmp_altitude} ; {gps_altitude} ; {latitude} ; {longitude} ; {timestamp}\n")

    def start_saving(self):
        if self.saving_data and self.file_name:
            try:
                response = requests.get(ESP32_URL)
                response.raise_for_status()
                data = response.json()

                self.save_to_file(
                    data['dht_temperature'], data['dht_humidity'], data['bmp_temperature'], 
                    data['bmp_pressure'], data['bmp_altitude'], data['gps_altitude'], 
                    data['latitude'], data['longitude'], data['timestamp']
                )
            except requests.RequestException as e:
                messagebox.showerror("Błąd", f"Błąd pobierania danych: {e}")
            
            self.save_job = self.root.after(self.save_interval, self.start_saving)

    def force_save_data(self):
        if self.file_name:
            try:
                response = requests.get(ESP32_URL)
                response.raise_for_status()
                data = response.json()
                
                # Zapisuje dane do pliku
                self.save_to_file(
                    data['dht_temperature'], data['dht_humidity'], data['bmp_temperature'], 
                    data['bmp_pressure'], data['bmp_altitude'], data['gps_altitude'], 
                    data['latitude'], data['longitude'], data['timestamp']
                )
            except requests.RequestException as e:
                messagebox.showerror("Błąd", f"Błąd pobierania danych: {e}")
        else:
            messagebox.showerror("Błąd", "Zapis nie jest włączony!")

if __name__ == "__main__":
    root = tk.Tk()
    app = ESP32App(root)
    root.mainloop()
