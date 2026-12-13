/**
 * @file PiCalculator.cpp
 * @brief Implementacja klasy PiCalculator.
 */

#include "PiCalculator.h"

#include <chrono>
#include <numeric>
#include <stdexcept>
#include <thread>
#include <vector>

PiCalculator::PiCalculator(std::uint64_t num_steps, unsigned int num_threads)
    : num_steps_(num_steps), num_threads_(num_threads) {
    if (num_steps_ == 0) {
        throw std::invalid_argument("Liczba podzialow musi byc wieksza od zera.");
    }
    if (num_threads_ == 0) {
        throw std::invalid_argument("Liczba watkow musi byc wieksza od zera.");
    }
}

CalculationResult PiCalculator::calculate() const {
    const double step = 1.0 / static_cast<double>(num_steps_);


    ///< Wyrazenie lambda definiujace funkcje podcalkowa f(x) = 4 / (1 + x^2)
    const auto integrand = [](double x) noexcept -> double {
        return 4.0 / (1.0 + x * x);
    };


    ///< Ograniczenie liczby watkow, jesli jest ich wiecej niz krokow

    const unsigned int active_threads =
        (num_threads_ > num_steps_) ? static_cast<unsigned int>(num_steps_) : num_threads_;

    std::vector<std::thread> threads;
    threads.reserve(active_threads);

    std::vector<double> partial_sums(active_threads, 0.0);

    const std::uint64_t base_chunk = num_steps_ / active_threads;
    const std::uint64_t remainder = num_steps_ % active_threads;

    const auto start_time = std::chrono::steady_clock::now();

    std::uint64_t current_start = 0;
    for (unsigned int t = 0; t < active_threads; ++t) {
        const std::uint64_t chunk_size = base_chunk + (t < remainder ? 1ULL : 0ULL);
        const std::uint64_t start_idx = current_start;
        const std::uint64_t end_idx = start_idx + chunk_size;
        current_start = end_idx;

        // Uruchomienie watku z uzyciem wyrazenia lambda (metoda punktu srodkowego)
        threads.emplace_back([start_idx, end_idx, step, &integrand, &partial_sums, t]() noexcept {
            double local_sum = 0.0;
            for (std::uint64_t i = start_idx; i < end_idx; ++i) {
                const double x = (static_cast<double>(i) + 0.5) * step;
                local_sum += integrand(x);
            }
            partial_sums[t] = local_sum;
        });
    }

    for (auto& th : threads) {
        if (th.joinable()) {
            th.join();
        }
    }

    const double total_sum = std::accumulate(partial_sums.begin(), partial_sums.end(), 0.0);
    const double pi = total_sum * step;

    const auto end_time = std::chrono::steady_clock::now();
    const std::chrono::duration<double> elapsed = end_time - start_time;

    return CalculationResult{pi, elapsed.count()};
}

std::uint64_t PiCalculator::getNumSteps() const noexcept {
    return num_steps_;
}

unsigned int PiCalculator::getNumThreads() const noexcept {
    return num_threads_;
}
