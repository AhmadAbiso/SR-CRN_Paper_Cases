#ifndef NETSMOKE_BUBBLE_EMULSION_EXCHANGE_H
#define NETSMOKE_BUBBLE_EMULSION_EXCHANGE_H

// =============================================================================
//  bubble_emulsion_exchange.h
//
//  Pure (OpenSMOKE-free) mathematics of the bubble-emulsion interphase exchange
//  used by NetSMOKE::BubbleEmulsionExchanger and emitted by the catalytic FBR
//  network generator.
//
//  Default two-stream model (discrete mixed compartment form):
//     dN_j = K_be * V_seg * ( c_{b,j,out} - c_{e,j,out} )        [mol/s]
//  with
//     K_be    volumetric interchange coefficient            [1/s]
//     V_seg   transfer volume of the bubble compartment     [m3]
//     c_j     molar concentration of species j in the phase [mol/m3]
//  Optional local reacting-cell reference uses c_e,in instead, sampled from
//  the local PSR outlet. Its numerical carrier returns to that same PSR.
//
//  Properties guaranteed by construction (and asserted by the unit tests):
//    1. Equal compositions => zero transfer for every species.
//    2. Sign follows the concentration difference (bubble->emulsion when c_b > c_e).
//    3. Total mass conservation: the two phases receive equal and opposite
//       species masses .
//    4. Implicit exchange is bounded; local reference rejects insufficient
//       carrier capacity instead of clipping the physical transfer law.
//    5. Zero or negative K_be or V_seg => zero transfer.
// =============================================================================

#include <algorithm>
#include <cmath>
#include <stdexcept>
#include <vector>

namespace NetSMOKE
{
    namespace Exchange
    {
        /// Result of one exchange computation.
        struct ExchangeResult
        {
            std::vector<double> dN;      // species molar transfer, mol/s (positive: bubble -> emulsion)
            double transferred_mass;     // sum_j W_j * dN_j, kg/s
            std::vector<double> w_b_out; // bubble outlet mass fractions
            std::vector<double> w_e_out; // emulsion outlet mass fractions
            double m_b_out;              // bubble outlet mass flow, kg/s
            double m_e_out;              // emulsion outlet mass flow, kg/s
        };

        /// Compute the species-wise bubble-emulsion exchange and the updated
        /// stream states. All inputs in SI.
        ///
        ///   m_b, m_e      phase mass flow rates                     [kg/s]
        ///   w_b, w_e      phase mass fractions (same length)        [-]
        ///   molecular_w   species molecular weights                  [kg/mol]
        ///   T             temperature                                [K]
        ///   P             pressure                                    [Pa]
        ///   K_be          interchange coefficient                     [1/s]
        ///   V_seg         compartment transfer volume                 [m3]
        ///   R             gas constant (default 8314.4626 J/kmol/K)   [J/(kmol K)]
        ///
        /// Concentrations are evaluated with the ideal-gas law at (T, P):
        ///   c_j = 1000 P x_j / (R T), with x_j from mass fractions and molecular weights.
        inline ExchangeResult compute_exchange(const std::vector<double> &w_b,
                                               const std::vector<double> &w_e,
                                               double m_b, double m_e,
                                               const std::vector<double> &molecular_w,
                                               double T, double P,
                                               double K_be, double V_seg,
                                               double R = 8314.4626,
                                               bool emulsion_reference_inlet = false)
        {
            const std::size_t n = w_b.size();
            if (w_e.size() != n || molecular_w.size() != n)
                throw std::invalid_argument("bubble_emulsion_exchange::compute_exchange: size mismatch");
            if (T <= 0. || P <= 0. || R <= 0.)
                throw std::invalid_argument("bubble_emulsion_exchange::compute_exchange: invalid T/P/R");

            ExchangeResult res;
            res.dN.assign(n, 0.);
            res.w_b_out = w_b;
            res.w_e_out = w_e;
            res.m_b_out = m_b;
            res.m_e_out = m_e;
            res.transferred_mass = 0.;

            const double capacity = K_be * V_seg; // m3/s (volumetric exchange capacity)
            if (!(capacity > 0.) || m_b <= 0. || m_e <= 0.)
                return res; // no exchange

            // Mole fractions and concentrations of each phase
            std::vector<double> x_b(n, 0.), x_e(n, 0.);
            double sum_xb = 0., sum_xe = 0.;
            for (std::size_t j = 0; j < n; ++j)
            {
                if (molecular_w[j] <= 0.)
                    throw std::invalid_argument("bubble_emulsion_exchange::compute_exchange: non-positive molecular weight");
                x_b[j] = w_b[j] / molecular_w[j];
                x_e[j] = w_e[j] / molecular_w[j];
                sum_xb += x_b[j];
                sum_xe += x_e[j];
            }
            if (sum_xb <= 0. || sum_xe <= 0.)
                throw std::invalid_argument("bubble_emulsion_exchange::compute_exchange: empty phase composition");
            const double c_scale = 1000. * P / (R * T); // mol/m3; R is J/(kmol K)
            std::vector<double> c_b(n), c_e(n);
            for (std::size_t j = 0; j < n; ++j)
            {
                c_b[j] = c_scale * (x_b[j] / sum_xb);
                c_e[j] = c_scale * (x_e[j] / sum_xe);
            }

            // Implicit mixed-compartment exchange: evaluate the driving force
            // at the two outlet states. Each phase retains its molar throughput
            // (sum dN = 0). This is bounded at arbitrary K without species-wise
            // clipping that would destroy equimolar counter-diffusion.
            const double molar_b = m_b * sum_xb;
            const double molar_e = m_e * sum_xe;
            const double conductance = capacity * c_scale; // mol/s
            // Inlet reference is the composition of the locally reacting PSR,
            // sampled by a numerical carrier that returns to that same PSR.
            // The carrier cancels from its steady species balance. Evaluating
            // exchange at this reference removes artificial carrier resistance:
            // dN = g * (xb_out - xe_PSR), xb_out = xb_in - dN/nb.
            const double effective = 1. / (1. / conductance + 1. / molar_b +
                (emulsion_reference_inlet ? 0. : 1. / molar_e));
            if (emulsion_reference_inlet && effective > molar_e * (1. + 1.e-12))
                throw std::invalid_argument("local exchange requires a larger numerical emulsion carrier; no transfer was clipped");
            for (std::size_t j = 0; j < n; ++j)
                res.dN[j] = effective * (x_b[j] / sum_xb - x_e[j] / sum_xe);

            res.transferred_mass = 0.;
            for (std::size_t j = 0; j < n; ++j)
                res.transferred_mass += res.dN[j] * molecular_w[j];

            res.m_b_out = m_b - res.transferred_mass;
            res.m_e_out = m_e + res.transferred_mass;

            res.w_b_out.assign(n, 0.);
            res.w_e_out.assign(n, 0.);
            if (res.m_b_out > 0.)
            {
                for (std::size_t j = 0; j < n; ++j)
                    res.w_b_out[j] = (m_b * w_b[j] - res.dN[j] * molecular_w[j]) / res.m_b_out;
            }
            else
            {
                res.w_b_out = w_b; // degenerate (whole phase transferred); keep last composition
            }
            if (res.m_e_out > 0.)
            {
                for (std::size_t j = 0; j < n; ++j)
                    res.w_e_out[j] = (m_e * w_e[j] + res.dN[j] * molecular_w[j]) / res.m_e_out;
            }
            else
            {
                res.w_e_out = w_e;
            }

            // Numerical cleanup
            for (std::size_t j = 0; j < n; ++j)
            {
                res.w_b_out[j] = std::max(0., res.w_b_out[j]);
                res.w_e_out[j] = std::max(0., res.w_e_out[j]);
            }

            return res;
        }
    } // namespace Exchange
} // namespace NetSMOKE

#endif // NETSMOKE_BUBBLE_EMULSION_EXCHANGE_H
