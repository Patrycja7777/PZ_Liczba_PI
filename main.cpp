/**
 * @file main.cpp
 * @brief Punkt wejscia programu obliczajacego liczbe PI wielowatkowo.
 *
 * Program obsluguje uruchomienie:
 * 1) Z argumentami wiersza polecen: ./pi_calc <liczba_podzialow> <liczba_watkow>
 * 2) Interaktywnie (bez argumentow) - pobiera dane ze standardowego wejscia.
 */

#include "PiCalculator.h"

#include <cstdint>
#include <exception>
#include <iomanip>
#include <iostream>
#include <string>

namespace {

/**
 * @brief Parsuje napis na liczbe calkowita bez znaku (uint64_t).
 */
std::uint64_t parseUint64(const std::string& text) {
    if (text.empty() || text.find_first_not_of("0123456789") != std::string::npos) {
        throw std::invalid_argument("Wartosc musi byc nieujemna liczba calkowita: " + text);
    }
    std::size_t pos = 0;
    const unsigned long long value = std::stoull(text, &pos);
    if (pos != text.size()) {
        throw std::invalid_argument("Nieprawidlowy format liczby: " + text);
    }
    return static_cast<std::uint64_t>(value);
}

/**
 * @brief Parsuje i waliduje liczbe watkow.
 */
unsigned int parseThreads(const std::string& text) {
    const std::uint64_t parsed_threads = parseUint64(text);
    if (parsed_threads == 0 || parsed_threads > 100000) {
        throw std::invalid_argument("Nieprawidlowa liczba watkow (dozwolony zakres: 1-100000).");
    }
    return static_cast<unsigned int>(parsed_threads);
}

} // namespace

int main(int argc, char* argv[]) {
    std::uint64_t num_steps = 0;
    unsigned int num_threads = 0;

    try {
        if (argc == 3) {
            num_steps = parseUint64(argv[1]);
            num_threads = parseThreads(argv[2]);
        } else if (argc == 1) {
            std::string steps_input;
            std::string threads_input;

            std::cout << "Podaj liczbe podzialow przedzialu calkowania (np. 100000000): ";
            if (!(std::cin >> steps_input)) {
                throw std::invalid_argument("Blad odczytu liczby podzialow.");
            }
            num_steps = parseUint64(steps_input);

            std::cout << "Podaj liczbe watkow (np. 1-50): ";
            if (!(std::cin >> threads_input)) {
                throw std::invalid_argument("Blad odczytu liczby watkow.");
            }
            num_threads = parseThreads(threads_input);
        } else {
            std::cerr << "Uzycie: " << argv[0] << " [liczba_podzialow liczba_watkow]\n";
            return 1;
        }

        const PiCalculator calculator(num_steps, num_threads);
        const CalculationResult result = calculator.calculate();

        std::cout << std::fixed << std::setprecision(15);
        std::cout << "Liczba podzialow: " << calculator.getNumSteps() << "\n";
        std::cout << "Liczba watkow:    " << calculator.getNumThreads() << "\n";
        std::cout << "Obliczone PI:     " << result.pi_value << "\n";
        std::cout << std::setprecision(6);
        std::cout << "Czas obliczen:    " << result.elapsed_seconds << " s\n";
    } catch (const std::exception& ex) {
        std::cerr << "Blad: " << ex.what() << "\n";
        return 1;
    }

    return 0;
}
