/**
 * @file PiCalculator.h
 * @brief Deklaracja klasy PiCalculator do wielowatkowego obliczania liczby PI.
 */

#ifndef PI_CALCULATOR_H
#define PI_CALCULATOR_H

#include <cstdint>

/**
 * @struct CalculationResult
 * @brief Struktura przechowujaca wynik obliczen oraz czas ich wykonania.
 */
struct CalculationResult {
    double pi_value;        ///< Przyblizona wartosc liczby PI
    double elapsed_seconds; ///< Czas wykonania obliczen w sekundach
};

/**
 * @class PiCalculator
 * @brief Klasa realizujaca calkowanie numeryczne funkcji f(x) = 4 / (1 + x^2) na przedziale [0, 1].
 */
class PiCalculator {
public:
    /**
     * @brief Konstruktor klasy PiCalculator.
     * @param num_steps Liczba podzialow przedzialu calkowania [0, 1].
     * @param num_threads Liczba watkow uzytych do zrownoleglenia obliczen.
     * @throws std::invalid_argument Jesli num_steps == 0 lub num_threads == 0.
     */
    PiCalculator(std::uint64_t num_steps, unsigned int num_threads);

    /**
     * @brief Oblicza przyblizona wartosc liczby PI z uzyciem std::thread i wyrazen lambda.
     * @return Struktura CalculationResult zawierajaca wynik oraz czas obliczen.
     */
    CalculationResult calculate() const;

    /**
     * @brief Zwraca liczbe podzialow przedzialu.
     * @return Liczba podzialow.
     */
    std::uint64_t getNumSteps() const noexcept;

    /**
     * @brief Zwraca liczbe watkow.
     * @return Liczba watkow.
     */
    unsigned int getNumThreads() const noexcept;

private:
    std::uint64_t num_steps_;   ///< Liczba podzialow przedzialu calkowania
    unsigned int num_threads_;  ///< Liczba watkow roboczych
};

#endif // PI_CALCULATOR_H
