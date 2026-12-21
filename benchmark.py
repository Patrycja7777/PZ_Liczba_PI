import csv
import os
import re
import subprocess
import matplotlib.pyplot as plt

# ================= KONFIGURACJA =================
MINGW_BIN = r"C:\Program Files\JetBrains\CLion 2026.3.0.3\bin\mingw\bin"
os.environ["PATH"] = MINGW_BIN + os.pathsep + os.environ.get("PATH", "")

EXECUTABLE_PATH = r"cmake-build-debug\PZ_Liczba_PI.exe"

STEPS_LIST = [100_000_000, 1_000_000_000, 3_000_000_000]
THREADS_RANGE = range(1, 51)  # od 1 do 50 włącznie

CSV_OUTPUT = "wyniki.csv"
PLOT_OUTPUT = "wykres_pi.png"
# ================================================

# Wzorce regex dopasowane do formatu wyjścia z main.cpp
RE_PI = re.compile(r"Obliczone PI:\s+([0-9.]+)")
RE_TIME = re.compile(r"Czas obliczen:\s+([0-9.]+)\s*s")


def run_benchmark():
    if not os.path.isfile(EXECUTABLE_PATH):
        raise FileNotFoundError(
            f"Nie znaleziono pliku '{EXECUTABLE_PATH}'. "
            "Upewnij się, że skrypt znajduje się w tym samym folderze co plik .exe "
            "lub podaj poprawną ścieżkę w zmiennej EXECUTABLE_PATH."
        )

    results = []
    # Struktura do wygodnego rysowania wykresu: {liczba_podzialow: ([watki], [czasy])}
    plot_data = {steps: ([], []) for steps in STEPS_LIST}

    total_runs = len(STEPS_LIST) * len(THREADS_RANGE)
    current_run = 0

    print(f"Rozpoczynam testy ({total_runs} uruchomień)...\n")

    for steps in STEPS_LIST:
        print(f"=== Testowanie dla {steps:,} podziałów ===".replace(",", " "))
        for threads in THREADS_RANGE:
            current_run += 1

            # Uruchomienie programu z argumentami wiersza poleceń: <liczba_podzialow> <liczba_watkow>
            proc = subprocess.run(
                [EXECUTABLE_PATH, str(steps), str(threads)],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace"
            )

            if proc.returncode != 0:
                print(f"[BŁĄD] podziały={steps}, wątki={threads}: {proc.stderr.strip()}")
                continue

            stdout = proc.stdout
            match_pi = RE_PI.search(stdout)
            match_time = RE_TIME.search(stdout)

            if not match_pi or not match_time:
                print(f"[OSTRZEŻENIE] Nie udało się sparsować wyjścia dla ({steps}, {threads}):\n{stdout}")
                continue

            pi_value = match_pi.group(1)
            elapsed_time = float(match_time.group(1))

            results.append({
                "liczba_podzialow": steps,
                "liczba_watkow": threads,
                "czas_s": elapsed_time,
                "wyliczone_pi": pi_value
            })

            plot_data[steps][0].append(threads)
            plot_data[steps][1].append(elapsed_time)

            print(
                f"[{current_run:3d}/{total_runs}] Wątki: {threads:2d} | "
                f"Czas: {elapsed_time:.6f} s | PI: {pi_value}"
            )

    return results, plot_data


def save_to_csv(results, filename):
    fieldnames = ["liczba_podzialow", "liczba_watkow", "czas_s", "wyliczone_pi"]
    with open(filename, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, delimiter=";")
        writer.writeheader()
        writer.writerows(results)
    print(f"\nZapisano wyniki do pliku: {filename}")


def generate_plot(plot_data, filename):
    plt.figure(figsize=(11, 6.5))

    markers = ["o", "s", "^"]
    colors = ["#1f77b4", "#ff7f0e", "#2ca02c"]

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

    plt.title("Czas obliczania liczby π w zależności od liczby wątków", fontsize=14, fontweight="bold", pad=12)
    plt.xlabel("Liczba wątków", fontsize=12)
    plt.ylabel("Czas obliczeń [s]", fontsize=12)

    plt.xticks(range(1, 51, 2))  # Czytelniejsze podziałki na osi X (1, 3, 5, ..., 49)
    plt.xlim(0.5, 50.5)
    plt.ylim(bottom=0)

    plt.grid(True, linestyle="--", alpha=0.6)
    plt.legend(title="Liczba przedziałów całkowania", fontsize=10, title_fontsize=10.5)

    plt.tight_layout()
    plt.savefig(filename, dpi=300)
    plt.close()
    print(f"Zapisano wykres do pliku: {filename} (300 DPI)")


if __name__ == "__main__":
    results_data, chart_data = run_benchmark()
    if results_data:
        save_to_csv(results_data, CSV_OUTPUT)
        generate_plot(chart_data, PLOT_OUTPUT)
        print("\nWszystkie testy zakończone pomyślnie.")
    else:
        print("\nBrak danych do zapisania.")
