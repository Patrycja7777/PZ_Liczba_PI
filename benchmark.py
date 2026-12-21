## @file benchmark.py
#  @brief Skrypt automatyzujący testy wydajnościowe wielowątkowego programu obliczającego liczbę PI.
#  @details Skrypt uruchamia skompilowany plik wykonywalny C++ dla zadanych wartości liczby podziałów
#           oraz zakresu liczby wątków, parsuje wyniki ze standardowego wyjścia, zapisuje je do pliku CSV
#           oraz generuje wykres zależności czasu obliczeń od liczby wątków.

import csv
import os
import re
import subprocess
import matplotlib.pyplot as plt

# ================= KONFIGURACJA =================

## Ścieżka do katalogu z bibliotekami uruchomieniowymi MinGW (DLL) wymaganymi przez plik .exe.
MINGW_BIN = r"C:\Program Files\JetBrains\CLion 2026.3.0.3\bin\mingw\bin"

# Dodanie katalogu MinGW na początek zmiennej środowiskowej PATH dla procesów potomnych
os.environ["PATH"] = MINGW_BIN + os.pathsep + os.environ.get("PATH", "")

## Ścieżka do skompilowanego programu C++ obliczającego liczbę PI.
EXECUTABLE_PATH = r"cmake-build-debug\PZ_Liczba_PI.exe"

## Lista testowanych wartości liczby podziałów przedziału całkowania.
STEPS_LIST = [100_000_000, 1_000_000_000, 3_000_000_000]

## Zakres testowanej liczby wątków (od 1 do 50 włącznie).
THREADS_RANGE = range(1, 51)

## Nazwa wyjściowego pliku CSV z zebranymi wynikami pomiarów.
CSV_OUTPUT = "wyniki.csv"

## Nazwa wyjściowego pliku graficznego z wygenerowanym wykresem.
PLOT_OUTPUT = "wykres_pi.png"

# ================================================

## Wyrażenie regularne do wyodrębnienia obliczonej wartości PI ze standardowego wyjścia programu.
RE_PI = re.compile(r"Obliczone PI:\s+([0-9.]+)")

## Wyrażenie regularne do wyodrębnienia czasu wykonania (w sekundach) ze standardowego wyjścia programu.
RE_TIME = re.compile(r"Czas obliczen:\s+([0-9.]+)\s*s")


def run_benchmark():
    """!
    @brief Uruchamia serię testów wydajnościowych programu C++ dla wszystkich kombinacji parametrów.
    @details Iteruje po liście liczby podziałów (STEPS_LIST) oraz zakresie liczby wątków (THREADS_RANGE),
             wywołuje plik wykonywalny przez moduł subprocess, parsuje wyniki i zbiera je do dalszego przetwarzania.
    @return Krotka (results, plot_data), gdzie:
            - results: lista słowników z pełnymi wynikami każdego uruchomienia,
            - plot_data: słownik {liczba_podzialow: ([watki], [czasy])} przygotowany pod wykres.
    @exception FileNotFoundError Rzucany, gdy plik wykonywalny pod ścieżką EXECUTABLE_PATH nie istnieje.
    """
    if not os.path.isfile(EXECUTABLE_PATH):
        raise FileNotFoundError(
            f"Nie znaleziono pliku '{EXECUTABLE_PATH}'. "
            "Upewnij się, że skrypt znajduje się w tym samym folderze co plik .exe "
            "lub podaj poprawną ścieżkę w zmiennej EXECUTABLE_PATH."
        )

    results = []
    # Inicjalizacja struktury danych do wykresu: osobne listy wątków i czasów dla każdej liczby podziałów
    plot_data = {steps: ([], []) for steps in STEPS_LIST}

    total_runs = len(STEPS_LIST) * len(THREADS_RANGE)
    current_run = 0

    print(f"Rozpoczynam testy ({total_runs} uruchomień)...\n")

    for steps in STEPS_LIST:
        print(f"=== Testowanie dla {steps:,} podziałów ===".replace(",", " "))
        for threads in THREADS_RANGE:
            current_run += 1

            # Uruchomienie procesu C++ z argumentami wiersza poleceń: <liczba_podzialow> <liczba_watkow>
            proc = subprocess.run(
                [EXECUTABLE_PATH, str(steps), str(threads)],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace"
            )

            # Pominięcie pomiaru w przypadku niezerowego kodu zakończenia programu
            if proc.returncode != 0:
                print(f"[BŁĄD] podziały={steps}, wątki={threads}: {proc.stderr.strip()}")
                continue

            # Parsowanie wyjścia standardowego (stdout) za pomocą wyrażeń regularnych
            stdout = proc.stdout
            match_pi = RE_PI.search(stdout)
            match_time = RE_TIME.search(stdout)

            if not match_pi or not match_time:
                print(f"[OSTRZEŻENIE] Nie udało się sparsować wyjścia dla ({steps}, {threads}):\n{stdout}")
                continue

            pi_value = match_pi.group(1)
            elapsed_time = float(match_time.group(1))

            # Zapisanie pojedynczego rekordu do listy wyników (do eksportu CSV)
            results.append({
                "liczba_podzialow": steps,
                "liczba_watkow": threads,
                "czas_s": elapsed_time,
                "wyliczone_pi": pi_value
            })

            # Dopisanie punktu (liczba_watkow, czas) do danych wykresu
            plot_data[steps][0].append(threads)
            plot_data[steps][1].append(elapsed_time)

            print(
                f"[{current_run:3d}/{total_runs}] Wątki: {threads:2d} | "
                f"Czas: {elapsed_time:.6f} s | PI: {pi_value}"
            )

    return results, plot_data


def save_to_csv(results, filename):
    """!
    @brief Zapisuje zebrane wyniki pomiarów do pliku CSV.
    @details Używa średnika (;) jako separatora kolumn dla poprawnego otwierania w polskiej wersji Excela.
    @param results Lista słowników zawierających klucze: liczba_podzialow, liczba_watkow, czas_s, wyliczone_pi.
    @param filename Nazwa lub ścieżka docelowego pliku CSV.
    @return None
    """
    fieldnames = ["liczba_podzialow", "liczba_watkow", "czas_s", "wyliczone_pi"]
    with open(filename, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, delimiter=";")
        writer.writeheader()
        writer.writerows(results)
    print(f"\nZapisano wyniki do pliku: {filename}")


def generate_plot(plot_data, filename):
    """!
    @brief Generuje i zapisuje wykres zależności czasu obliczeń od liczby wątków.
    @details Tworzy wykres liniowy z osobną serią danych dla każdej liczby podziałów,
             dodaje legendę, siatkę oraz opisy osi, a następnie eksportuje go w rozdzielczości 300 DPI.
    @param plot_data Słownik w formacie {liczba_podzialow: ([watki], [czasy])}.
    @param filename Nazwa lub ścieżka wyjściowego pliku graficznego (np. PNG).
    @return None
    """
    plt.figure(figsize=(11, 6.5))

    markers = ["o", "s", "^"]
    colors = ["#1f77b4", "#ff7f0e", "#2ca02c"]

    # Rysowanie osobnej krzywej dla każdej testowanej liczby podziałów
    for (steps, (threads, times)), marker, color in zip(plot_data.items(), markers, colors):
        label = f"{steps:,} podziałów".replace(",", " ")
        plt.plot(
            threads,
            times,
            label=label,
            marker=marker,
            markersize=3.5,
            linewidth=1.6,
            color=color
        )

    # Konfiguracja tytułu, etykiet oraz zakresów osi
    plt.title("Czas obliczania liczby π w zależności od liczby wątków", fontsize=14, fontweight="bold", pad=12)
    plt.xlabel("Liczba wątków", fontsize=12)
    plt.ylabel("Czas obliczeń [s]", fontsize=12)

    plt.xticks(range(1, 51, 2))  # Podziałki na osi X co 2 wątki (1, 3, 5, ..., 49)
    plt.xlim(0.5, 50.5)
    plt.ylim(bottom=0)

    # Dodanie siatki pomocniczej i legendy
    plt.grid(True, linestyle="--", alpha=0.6)
    plt.legend(title="Liczba przedziałów całkowania", fontsize=10, title_fontsize=10.5)

    # Dopasowanie marginesów i zapis pliku w wysokiej rozdzielczości (300 DPI)
    plt.tight_layout()
    plt.savefig(filename, dpi=300)
    plt.close()
    print(f"Zapisano wykres do pliku: {filename} (300 DPI)")


# Punkt wejścia skryptu — uruchamia testy, zapisuje CSV i generuje wykres
if __name__ == "__main__":
    results_data, chart_data = run_benchmark()
    if results_data:
        save_to_csv(results_data, CSV_OUTPUT)
        generate_plot(chart_data, PLOT_OUTPUT)
        print("\nWszystkie testy zakończone pomyślnie.")
    else:
        print("\nBrak danych do zapisania.")
