#ifndef NETSMOKE_FLUIDIZATION_CORRELATIONS_H
#define NETSMOKE_FLUIDIZATION_CORRELATIONS_H

// =============================================================================
//  fluidization_correlations.h
//
//  Self-contained (OpenSMOKE-free) implementations of the bubbling-fluidised-bed
//  correlations used by the catalytic FBR network generator. Every function is
//  pure and deterministic so that it can be unit-tested directly
//  (src/tests/test_fluidization.cpp).
//
//  Sources of the published forms:
//    - Archimedes / Wen-Yu: C.Y. Wen, Y.H. Yu, AIChE J. 12 (1966) 610-612.
//    - Darton bubble size: R.C. Darton et al., Trans. Inst. Chem. Eng. 55 (1977)
//      274-280:
//          d_b(z) = 0.54 (u0 - u_mf)^0.4 (z + 4 sqrt(A0))^0.8 / g^0.2
//    - Bubble rise: J.F. Davidson, D. Harrison (1963): u_b = u0 - u_mf + 0.711 sqrt(g d_b)
//    - Kunii-Levenspiel: D. Kunii, O. Levenspiel, Fluidization Engineering, 2nd ed.
//      (1991), common bubble-volume basis:
//          K_bc = 4.5 u_mf/d_b + 5.85 D^0.5 g^0.25 / d_b^1.25
//          K_ce = 6.77 (epsilon_mf D u_b / d_b^3)^0.5
//          1/K_be = 1/K_bc + 1/K_ce
//
//  ALL quantities are SI (m, s, kg, Pa s, m2, m3, mol/m3).
// =============================================================================

#include <cmath>
#include <algorithm>
#include <limits>
#include <stdexcept>
#include <vector>

namespace NetSMOKE
{
    namespace Fluidization
    {
        constexpr double kGravity = 9.81;                   // g, m/s2
        constexpr double kDartonPrefactor = 0.54;           // Darton coefficient
        constexpr double kDartonExponentVelocity = 0.4;     // (u0-umf)^0.4
        constexpr double kDartonExponentHeight = 0.8;       // (z + 4 sqrt(A0))^0.8
        constexpr double kDartonExponentGravity = 0.2;      // g^-0.2
        constexpr double kBubbleRiseCoefficient = 0.711;    // Davidson-Harrison
        constexpr double kKbcFirstCoefficient = 4.5;        // Kunii-Levenspiel
        constexpr double kKbcSecondCoefficient = 5.85;      // Kunii-Levenspiel
        constexpr double kKceCoefficient = 6.77;            // Kunii-Levenspiel
        constexpr double kWenYuConstant1 = 33.7;            // Wen-Yu
        constexpr double kWenYuConstant2 = 0.0408;          // Wen-Yu
        constexpr double kColumnDiameterCapFraction = 0.60; // cap d_b at 60% of column diameter
        constexpr double kDefaultSphericity = 1.0;          // spherical particles

        /// True when u0 and umf define a valid bubbling-bed domain: both finite and
        /// strictly positive, and u0 strictly above umf (so (u0-umf) > 0). At/below
        /// minimum fluidization the bed is not bubbling and the Darton/bubble
        /// correlations are undefined or degenerate.
        inline bool is_valid_bubbling_domain(double u0, double umf)
        {
            return std::isfinite(u0) && std::isfinite(umf) && u0 > 0.0 && umf > 0.0 && (u0 > umf);
        }

        /// Archimedes number: Ar = g dp^3 rho_g (rho_p - rho_g) / mu_g^2  (dimensionless)
        inline double archimedes(double d_p, double rho_g, double rho_p, double mu_g)
        {
            if (d_p <= 0. || rho_g <= 0. || rho_p <= rho_g || mu_g <= 0.)
                throw std::invalid_argument("fluidization_correlations::archimedes: require d_p>0, rho_g>0, rho_p>rho_g, mu_g>0");
            return kGravity * std::pow(d_p, 3.) * rho_g * (rho_p - rho_g) / (mu_g * mu_g);
        }

        /// Wen-Yu minimum-fluidisation Reynolds number: Re_mf = sqrt(33.7^2 + 0.0408 Ar) - 33.7
        inline double wen_yu_re_mf(double Ar)
        {
            if (Ar < 0.)
                throw std::invalid_argument("fluidization_correlations::wen_yu_re_mf: Ar must be >= 0");
            return std::sqrt(kWenYuConstant1 * kWenYuConstant1 + kWenYuConstant2 * Ar) - kWenYuConstant1;
        }

        /// Minimum-fluidisation velocity: u_mf = Re_mf mu_g / (d_p rho_g)  [m/s]
        inline double minimum_fluidization_velocity(double Re_mf, double mu_g, double d_p, double rho_g)
        {
            if (d_p <= 0. || rho_g <= 0.)
                throw std::invalid_argument("fluidization_correlations::minimum_fluidization_velocity: require d_p>0, rho_g>0");
            return Re_mf * mu_g / (d_p * rho_g);
        }

        /// Voidage at minimum fluidisation from sphericity:
        /// epsilon_mf = (1/(14 psi))^(1/3)   (Wen-Yu approximation)
        inline double epsilon_mf_from_sphericity(double psi)
        {
            if (psi <= 0. || psi > 1.0001)
                throw std::invalid_argument("fluidization_correlations::epsilon_mf_from_sphericity: require 0 < psi <= 1");
            return std::pow(1.0 / (14.0 * psi), 1.0 / 3.0);
        }

        /// Bed height at minimum fluidisation: H_mf = m_bed / (A_c rho_p (1 - eps_mf))  [m]
        inline double bed_height_at_minimum_fluidization(double m_bed, double A_c, double rho_p, double eps_mf)
        {
            if (m_bed <= 0. || A_c <= 0. || rho_p <= 0. || eps_mf >= 1. || eps_mf < 0.)
                throw std::invalid_argument("fluidization_correlations::bed_height_at_minimum_fluidization: invalid inputs");
            return m_bed / (A_c * rho_p * (1.0 - eps_mf));
        }

        /// Darton bubble diameter (UNCAPPED), published form:
        ///   d_b(z) = 0.54 (u0 - u_mf)^0.4 (z + 4 sqrt(A0))^0.8 / g^0.2    [m]
        /// The excess velocity argument must already be (u0 - u_mf) in m/s.
        /// For u0 <= u_mf (no bubbling) the result is exactly 0.
        inline double darton_bubble_diameter_uncapped(double excess_velocity, double z, double A0, double gravity = kGravity)
        {
            if (excess_velocity < 0.)
                throw std::invalid_argument("fluidization_correlations::darton_bubble_diameter_uncapped: excess velocity must be >= 0");
            if (z < 0. || A0 < 0. || gravity <= 0.)
                throw std::invalid_argument("fluidization_correlations::darton_bubble_diameter_uncapped: invalid z/A0/g");
            if (excess_velocity == 0.)
                return 0.;
            return kDartonPrefactor * std::pow(excess_velocity, kDartonExponentVelocity) *
                   std::pow(z + 4.0 * std::sqrt(A0), kDartonExponentHeight) /
                   std::pow(gravity, kDartonExponentGravity);
        }

        /// Darton bubble diameter with the column-diameter cap applied AFTER the
        /// uncapped value has been computed:
        ///   d_b = min(d_b_uncapped, cap_fraction * column_diameter)
        inline double darton_bubble_diameter_capped(double excess_velocity, double z, double A0,
                                                    double column_diameter,
                                                    double cap_fraction = kColumnDiameterCapFraction,
                                                    double gravity = kGravity)
        {
            const double d_b = darton_bubble_diameter_uncapped(excess_velocity, z, A0, gravity);
            if (column_diameter <= 0.)
                throw std::invalid_argument("fluidization_correlations::darton_bubble_diameter_capped: column diameter must be > 0");
            const double cap = cap_fraction * column_diameter;
            return std::min(d_b, cap);
        }

        /// Bubble rise velocity (Davidson-Harrison):
        ///   u_b = u0 - u_mf + 0.711 sqrt(g d_b)   [m/s]
        inline double bubble_rise_velocity(double excess_velocity, double d_b, double gravity = kGravity)
        {
            if (excess_velocity < 0. || d_b < 0.)
                throw std::invalid_argument("fluidization_correlations::bubble_rise_velocity: invalid inputs");
            return excess_velocity + kBubbleRiseCoefficient * std::sqrt(gravity * d_b);
        }

        inline void require_nonnegative_finite(double value)
        {
            if (!std::isfinite(value) || value < 0.)
                throw std::invalid_argument("Fluidization exchange requires finite nonnegative inputs");
        }

        inline void require_voidage(double epsilon)
        {
            if (!std::isfinite(epsilon) || epsilon <= 0. || epsilon >= 1.)
                throw std::invalid_argument("Fluidization voidage must be finite and strictly between zero and one");
        }

        // Log-domain evaluation avoids overflowing intermediate products/powers.
        // Unrepresentable final rates are rejected, never silently saturated.
        inline double exchange_rate_from_log(double logarithm)
        {
            if (logarithm > std::log((std::numeric_limits<double>::max)()))
                throw std::overflow_error("Fluidization exchange rate exceeds double range");
            const double result = std::exp(logarithm);
            if (!std::isfinite(result))
                throw std::overflow_error("Fluidization exchange rate is not finite");
            return result;
        }

        inline double kunii_levenspiel_kbc(double u_mf, double d_b, double D,
                                           double gravity = kGravity)
        {
            require_nonnegative_finite(u_mf);
            require_nonnegative_finite(d_b);
            require_nonnegative_finite(D);
            if (!std::isfinite(gravity) || gravity <= 0.)
                throw std::invalid_argument("Kunii-Levenspiel gravity must be finite and positive");
            if (d_b == 0. || (u_mf == 0. && D == 0.))
                return 0.;
            const double conv = u_mf == 0. ? -std::numeric_limits<double>::infinity()
                                           : std::log(kKbcFirstCoefficient) + std::log(u_mf) - std::log(d_b);
            const double diff = D == 0. ? -std::numeric_limits<double>::infinity()
                                        : std::log(kKbcSecondCoefficient) + 0.5 * std::log(D) + 0.25 * std::log(gravity) - 1.25 * std::log(d_b);
            const double largest = (std::max)(conv, diff);
            return exchange_rate_from_log(largest + std::log1p(std::exp((std::min)(conv, diff) - largest)));
        }

        inline double kunii_levenspiel_kce(double epsilon_mf, double d_b, double D, double u_b)
        {
            require_nonnegative_finite(epsilon_mf);
            require_nonnegative_finite(d_b);
            require_nonnegative_finite(D);
            require_nonnegative_finite(u_b);
            // No bubble: voidage is not used in a bubbling correlation.
            if (d_b == 0.)
                return 0.;
            require_voidage(epsilon_mf);
            if (D == 0. || u_b == 0.)
                return 0.;
            return exchange_rate_from_log(std::log(kKceCoefficient) + 0.5 *
                                                                          (std::log(epsilon_mf) + std::log(D) + std::log(u_b) - 3. * std::log(d_b)));
        }

        inline double inverse_series_rate(double first, double second)
        {
            require_nonnegative_finite(first);
            require_nonnegative_finite(second);
            if (first == 0. || second == 0.)
                return 0.;
            const double small = (std::min)(first, second), large = (std::max)(first, second);
            return small / (1. + small / large); // no overflowing first*second or first+second
        }

        inline double kunii_levenspiel_kbe(double u_mf, double d_b, double D,
                                           double epsilon_mf, double u_b, double gravity = kGravity)
        {
            require_nonnegative_finite(u_mf);
            require_nonnegative_finite(d_b);
            require_nonnegative_finite(D);
            require_nonnegative_finite(epsilon_mf);
            require_nonnegative_finite(u_b);
            if (!std::isfinite(gravity) || gravity <= 0.)
                throw std::invalid_argument("Kunii-Levenspiel gravity must be finite and positive");
            if (d_b == 0.)
                return 0.;
            require_voidage(epsilon_mf);
            if (D == 0. || u_b == 0.)
                return 0.;
            const double bc = kunii_levenspiel_kbc(u_mf, d_b, D, gravity);
            const double ce = kunii_levenspiel_kce(epsilon_mf, d_b, D, u_b);
            return inverse_series_rate(bc, ce);
        }

        inline double scaled_exchange_rate(double unscaled, double factor)
        {
            require_nonnegative_finite(unscaled);
            require_nonnegative_finite(factor);
            if (factor == 0. || unscaled == 0.)
                return 0.;
            if (factor > 1. && unscaled > (std::numeric_limits<double>::max)() / factor)
                throw std::overflow_error("KbeFactor produces an unrepresentable exchange rate");
            return unscaled * factor;
        }

        inline bool needs_interphase_diffusivity(bool bubbling, double factor)
        {
            require_nonnegative_finite(factor);
            return bubbling && factor > 0.;
        }

        inline void require_mixture_diffusivity_feed(const double *y, std::size_t count)
        {
            if (!y || count == 0)
                throw std::invalid_argument("Missing interphase diffusion feed");
            std::size_t participating = 0;
            for (std::size_t i = 0; i < count; ++i)
            {
                require_nonnegative_finite(y[i]);
                if (y[i] > 0.)
                    ++participating;
            }
            if (participating < 2)
                throw std::invalid_argument("MixtureAveraged interphase diffusion requires a mixed feed; pure feed requires explicit @InterphaseDiffusivity (no molecular self-diffusion inferred)");
        }

        /// D_eff = sum(y_i) / sum(y_i/D_i), positive participants only.
        /// One common scalar preserves the existing equimolar exchanger; this is
        /// not a species-selective multicomponent diffusion solution.
        inline double harmonic_mixture_diffusivity(const double *y, const double *D, std::size_t count)
        {
            if (!y || !D || count == 0)
                throw std::invalid_argument("Missing mixture diffusion arrays");
            double max_y_log = -std::numeric_limits<double>::infinity();
            double max_ratio_log = max_y_log;
            for (std::size_t i = 0; i < count; ++i)
            {
                require_nonnegative_finite(y[i]);
                if (y[i] == 0.)
                    continue; // absent-species D may be undefined
                if (!std::isfinite(D[i]) || D[i] <= 0.)
                    throw std::invalid_argument("Positive feed species requires finite positive mixture diffusivity; supply @InterphaseDiffusivity if undefined");
                max_y_log = (std::max)(max_y_log, std::log(y[i]));
                max_ratio_log = (std::max)(max_ratio_log, std::log(y[i]) - std::log(D[i]));
            }
            if (!std::isfinite(max_y_log))
                throw std::invalid_argument("Mixture diffusion feed has no positive species");
            double sum_y = 0., sum_ratio = 0.;
            for (std::size_t i = 0; i < count; ++i)
                if (y[i] > 0.)
                {
                    sum_y += std::exp(std::log(y[i]) - max_y_log);
                    sum_ratio += std::exp(std::log(y[i]) - std::log(D[i]) - max_ratio_log);
                }
            return exchange_rate_from_log(max_y_log - max_ratio_log + std::log(sum_y) - std::log(sum_ratio));
        }

        inline double harmonic_mixture_diffusivity(const std::vector<double> &y, const std::vector<double> &D)
        {
            if (y.size() != D.size())
                throw std::invalid_argument("Mixture diffusion array sizes differ");
            return harmonic_mixture_diffusivity(y.data(), D.data(), y.size());
        }

        /// Bubble-segment residence time (midpoint discretisation of tau_b,i = integral dz/u_b):
        ///   tau_i = dz / u_b(z_mid)   [s]
        inline double bubble_segment_residence_time(double dz, double u_b_mid)
        {
            if (dz < 0. || u_b_mid <= 0.)
                throw std::invalid_argument("fluidization_correlations::bubble_segment_residence_time: invalid inputs");
            return dz / u_b_mid;
        }

        /// Emulsion residence time including the emulsion-phase gas voidage:
        ///   tau_e = eps_e * V_e / Q_e,out   [s]
        inline double emulsion_residence_time(double eps_e, double V_e, double Q_e_out)
        {
            if (eps_e < 0. || eps_e > 1. || V_e <= 0. || Q_e_out <= 0.)
                throw std::invalid_argument("fluidization_correlations::emulsion_residence_time: invalid inputs");
            return eps_e * V_e / Q_e_out;
        }
    } // namespace Fluidization
} // namespace NetSMOKE

#endif // NETSMOKE_FLUIDIZATION_CORRELATIONS_H
