#include "fluidization_correlations.h"
#include "MinimumFluidizationLimit.h"

namespace NetSMOKE
{
	InputGenerator::InputGenerator(OpenSMOKE::ThermodynamicsMap_CHEMKIN &thermodynamicsMapGasIN,
								   OpenSMOKE::KineticsMap_CHEMKIN &kineticsMapGasIN,
								   OpenSMOKE::ThermodynamicsMap_Solid_CHEMKIN &thermodynamicsMapSolidIN,
								   OpenSMOKE::KineticsMap_Solid_CHEMKIN &kineticsMapSolidIN,
								   OpenSMOKE::TransportPropertiesMap_CHEMKIN &transportMapIN)
		: thermodynamicsMapGas(thermodynamicsMapGasIN),
		  kineticsMapGas(kineticsMapGasIN),
		  thermodynamicsMapSolid(thermodynamicsMapSolidIN),
		  kineticsMapSolid(kineticsMapSolidIN),
		  transportMap(transportMapIN)

	{
		std::cout << "Loni's input generator is called!" << std::endl;
	}

	void InputGenerator::ReadInputFBR(std::string filename)
	{
		std::string main_dictionary_name_ = "FluidizedBedReactor";
		// Defines the grammar rules
		NetSMOKE::Grammar_FluidizedBedReactor grammar_FBR;

		// Define the dictionaries
		OpenSMOKE::OpenSMOKE_DictionaryManager dictionaries;
		dictionaries.ReadDictionariesFromFile(filename);
		dictionaries(main_dictionary_name_).SetGrammar(grammar_FBR);

		// ------------------------------------------------------------------------------------------- //
		//                                     Feed Properties 			                 		       //
		// ------------------------------------------------------------------------------------------- //

		// Read Mass Flow rate of gas
		{
			double value;
			std::string units;
			if (dictionaries(main_dictionary_name_).CheckOption("@MassFlowRateGas") == true)
			{
				dictionaries(main_dictionary_name_).ReadMeasure("@MassFlowRateGas", value, units);
				if (units == "kg/s")
					mass_flow_rate_gas = value;
				else if (units == "g/s")
					mass_flow_rate_gas = value / 1000.;
				else if (units == "kg/h")
					mass_flow_rate_gas = value / 3600.;
				else
					OpenSMOKE::FatalErrorMessage("Gas mass flowrate units not supported");
				//	count_constraints++;
			}
		}

		// Read Mass Flow rate of solid
		{
			double value;
			std::string units;
			if (dictionaries(main_dictionary_name_).CheckOption("@MassFlowRateSolid") == true)
			{
				dictionaries(main_dictionary_name_).ReadMeasure("@MassFlowRateSolid", value, units);
				if (units == "kg/s")
					mass_flow_rate_solid = value;
				else if (units == "g/s")
					mass_flow_rate_solid = value / 1000.;
				else if (units == "kg/h")
					mass_flow_rate_solid = value / 3600.;
				else
					OpenSMOKE::FatalErrorMessage("Solid mass flowrate units not supported");
				//	count_constraints++;
			}
		}

		// Read inlet conditions gas
		{
			std::string name_of_inlet_gas_status_subdictionary;
			if (dictionaries(main_dictionary_name_).CheckOption("@InletStatusGas") == true)
				dictionaries(main_dictionary_name_).ReadDictionary("@InletStatusGas", name_of_inlet_gas_status_subdictionary);

			NetSMOKE::GetGasStatusFromDictionary(dictionaries(name_of_inlet_gas_status_subdictionary), thermodynamicsMapGas, T_Inlet_gas, P_Pa_Inlet, omega_Inlet_gas);
		}

		// Read inlet conditions solid
		{
			std::string name_of_inlet_solid_status_subdictionary;
			if (dictionaries(main_dictionary_name_).CheckOption("@InletStatusSolid") == true)
				dictionaries(main_dictionary_name_).ReadDictionary("@InletStatusSolid", name_of_inlet_solid_status_subdictionary);

			NetSMOKE::GetSolidStatusFromDictionary(dictionaries(name_of_inlet_solid_status_subdictionary), thermodynamicsMapSolid, T_Inlet_solid, rho_solid, omega_Inlet_solid);
		}

		{
			double value;
			std::string units;
			if (dictionaries(main_dictionary_name_).CheckOption("@BedGasVelocity") == true)
			{
				dictionaries(main_dictionary_name_).ReadMeasure("@BedGasVelocity", value, units);
				if (units == "m/s")
					v_bed = value;
				else
					OpenSMOKE::FatalErrorMessage("Gas velocity units not supported");
				//	count_constraints++;
			}
		}

		// ------------------------------------------------------------------------------------------- //
		//                                     Geometry of FBR 			                 		       //
		// ------------------------------------------------------------------------------------------- //

		{
			double value;
			std::string units;
			if (dictionaries(main_dictionary_name_).CheckOption("@BedDiameter") == true)
			{
				dictionaries(main_dictionary_name_).ReadMeasure("@BedDiameter", value, units);
				if (units == "m")
					diameter_bed = value;
				else if (units == "cm")
					diameter_bed = value / 100.;
				else if (units == "mm")
					diameter_bed = value / 1000.;
				else
					OpenSMOKE::FatalErrorMessage("Bed diameter units not supported");
				//	count_constraints++;
			}
		}

		{
			double value;
			std::string units;
			if (dictionaries(main_dictionary_name_).CheckOption("@BedHeight") == true)
			{
				dictionaries(main_dictionary_name_).ReadMeasure("@BedHeight", value, units);
				if (units == "m")
					height_bed = value;
				else if (units == "cm")
					height_bed = value / 100.;
				else if (units == "mm")
					height_bed = value / 1000.;
				else
					OpenSMOKE::FatalErrorMessage("Bed height units not supported");
				//	count_constraints++;
			}
		}

		{
			double value;
			std::string units;
			if (dictionaries(main_dictionary_name_).CheckOption("@FreeboardDiameter") == true)
			{
				dictionaries(main_dictionary_name_).ReadMeasure("@FreeboardDiameter", value, units);
				if (units == "m")
					diameter_freeboard = value;
				else if (units == "cm")
					diameter_freeboard = value / 100.;
				else if (units == "mm")
					diameter_freeboard = value / 1000.;
				else
					OpenSMOKE::FatalErrorMessage("Freeboard diameter units not supported");
				//	count_constraints++;
			}
		}

		{
			double value;
			std::string units;
			if (dictionaries(main_dictionary_name_).CheckOption("@FreeboardHeight") == true)
			{
				dictionaries(main_dictionary_name_).ReadMeasure("@FreeboardHeight", value, units);
				if (units == "m")
					height_freeboard = value;
				else if (units == "cm")
					height_freeboard = value / 100.;
				else if (units == "mm")
					height_freeboard = value / 1000.;
				else
					OpenSMOKE::FatalErrorMessage("Freeboard height units not supported");
				//	count_constraints++;
			}
		}

		{
			double value;
			std::string units;
			if (dictionaries(main_dictionary_name_).CheckOption("@DistributorHoleArea") == true)
			{
				dictionaries(main_dictionary_name_).ReadMeasure("@DistributorHoleArea", value, units);
				if (units == "m2")
					A_hole = value;
				else if (units == "cm2")
					A_hole = value / 10000.;
				else if (units == "mm2")
					A_hole = value / 1000000.; // um=μm
				else
					OpenSMOKE::FatalErrorMessage("Hole area unit not supported");
				//	count_constraints++;
			}
		}

		// ------------------------------------------------------------------------------------------- //
		//                                     Properties of bed		                 		       //
		// ------------------------------------------------------------------------------------------- //
		{
			double value;
			std::string units;
			if (dictionaries(main_dictionary_name_).CheckOption("@FluidizingMediumMass") == true)
			{
				dictionaries(main_dictionary_name_).ReadMeasure("@FluidizingMediumMass", value, units);
				if (units == "kg")
					mass_bed = value;
				else if (units == "g")
					mass_bed = value / 1000.;
				else
					OpenSMOKE::FatalErrorMessage("Mass units not supported");
				//	count_constraints++;
			}
		}

		{
			double value;
			std::string units;
			if (dictionaries(main_dictionary_name_).CheckOption("@FluidizingMediumParticleDiameter") == true)
			{
				dictionaries(main_dictionary_name_).ReadMeasure("@FluidizingMediumParticleDiameter", value, units);
				if (units == "m")
					diameter_particle = value;
				else if (units == "mm")
					diameter_particle = value / 1000.;
				else if (units == "um")
					diameter_particle = value / 1000000.; // um=μm
				else
					OpenSMOKE::FatalErrorMessage("Particle diameter units not supported");
				//	count_constraints++;
			}
		}

		{
			double value;
			std::string units;
			if (dictionaries(main_dictionary_name_).CheckOption("@FluidizingMediumParticleDensity") == true)
			{
				dictionaries(main_dictionary_name_).ReadMeasure("@FluidizingMediumParticleDensity", value, units);
				if (units == "kg/m3")
					rho_particle = value;
				else if (units == "kg/L" || units == "kg/l")
					rho_particle = value * 1000.;
				else if (units == "g/cm3")
					rho_particle = value * 1000.; // um=μm
				else
					OpenSMOKE::FatalErrorMessage("Density units not supported");
				//	count_constraints++;
			}
		}

		{
			int value;
			if (dictionaries(main_dictionary_name_).CheckOption("@ModelBubbleNumber") == true)
			{
				dictionaries(main_dictionary_name_).ReadInt("@ModelBubbleNumber", value);
				if (value < 10 && value >= 0)
					bubble_number = value;
				else
					OpenSMOKE::FatalErrorMessage("Model not supported: " + value);
			}
		}
	}

	void InputGenerator::RN_NoBubble()
	{

		// ------------------------------------------------------------------------------------------- //
		//                                     Estimate parameters (tau)                 		       //
		// ------------------------------------------------------------------------------------------- //
		Ac_bed = pow(diameter_bed, 2) * pi / 4; // Cross-sectional area of bed

		// double A_hole = 0; //Darton. It can also be a user input depending on the bed's gas distributor?

		double rho_gas, f_devol, mu_gas;
		std::vector<double> omegaG_guess;
		std::vector<double> omegaS_guess;

		CrudeGuess(rho_gas, mu_gas, f_devol, omegaG_guess, omegaS_guess);

		std::cout << "Loni, rho_gas outside: " << rho_gas << std::endl;

		if (v_bed == -1)																		// if bed velocity is not defined by user
			v_bed = ((mass_flow_rate_gas + f_devol * mass_flow_rate_solid) / rho_gas) / Ac_bed; // Gas velocity inside the bed
		// Should I take the average of feed gas and total gas (after devol.) velocities? Because only than I get the same results

		double Hex, del, vmf;
		GetH_and_del(Hex, del, vmf, rho_gas, mu_gas);

		double Vbed = pi * Hex * pow(diameter_bed, 2) / 4; // check here, eq 58 Mensi
		std::cout << "del: " << del << std::endl;
		//		std::cout<<"Void fraction at min fluidization: " << epsmf << std::endl;
		//		std::cout<<"dbub is: " << dbub << std::endl;
		std::cout << "Expanded bed height (m) is: " << Hex << std::endl;
		//		std::cout<<"Volume of bed (cm3) is: " << Vbed*1000000 << std::endl;
		std::cout << "A_hole(m2): " << A_hole << std::endl;
		tau_spsr = Hex / v_bed;

		std::cout << "tau_spsr(s): " << tau_spsr << std::endl;

		// For PFR (Freeboard + not fluidized portion of the bed) residence time
		double tau_pfr1 = (height_bed - Hex) / v_bed; // TODO: We need to check if expanded bed height exceeds total bed height

		double Ac_freeboard = pi * pow(diameter_freeboard, 2) / 4;
		double v_freeboard = (v_bed * Ac_bed) / Ac_freeboard; // Assumption: Same volumetric flowrate inside the bed and freeboard
		double tau_pfr2 = height_freeboard / v_freeboard;

		tau_pfr = tau_pfr1 + tau_pfr2;
		std::cout << "tau_pfr(s): " << tau_pfr << std::endl;

		// ------------------------------------------------------------------------------------------- //
		//                                     CreateInputRN			                 		       //
		// ------------------------------------------------------------------------------------------- //

		std::ofstream o("inputRN.dic", std::ios_base::ate);
		// General Options
		o << "@GeneralOptions\nSystemPressure " << P_Pa_Inlet << " Pa\nSolidDensity " << rho_solid << " kg/m3\nTearStream automatic\n//\n"
		  << std::endl;

		// Mixer M1
		o << "@Mixer M1\nEnergy Isothermal\nTemperature " << T_Inlet_gas
		  << " K\nInlet_stream 1,7;\nOutlet_stream 2\n//\n"
		  << std::endl;

		// Reactor R1 (spsr)
		o << "@Reactor R1\nType PSR\nPhase Mix\nEnergy Isothermal\nTemperature " << T_Inlet_gas << " K\nResidenceTime "
		  << tau_spsr << " s\nInlet_stream 2\nOutlet_stream 3\n//\n"
		  << std::endl;

		// Phase-splitter PS1
		o << "@Phase-splitter PS1\nInlet_stream 3\nOutlet_stream 4,Solid\n"
		  << std::setw(14) << "" << "5,Gas;\n//\n"
		  << std::endl;

		// Splitter S1
		// TODO: How to decide splitting ratio?
		o << "@Splitter S1\nOutlet_stream 6,0.05\n"
		  << std::setw(14) << "" << "7,0.95;\nInlet_stream 4\n//\n"
		  << std::endl;

		// Reactor R2 (Freeboard PFR)
		o << "@Reactor R2\nType PFR\nPhase Gas\nEnergy Isothermal\nTemperature " << T_Inlet_gas
		  << " K\nResidenceTime " << tau_pfr << " s\nInlet_stream 5\nOutlet_stream 8\n//\n"
		  << std::endl;

		// Stream 1 (Mixed feed)
		std::vector<std::string> v1 = thermodynamicsMapGas.NamesOfSpecies();
		std::vector<std::string> v2 = thermodynamicsMapSolid.NamesOfSpecies();

		o << "@Stream 1\nPhase Mix\nMassFlowRate " << mass_flow_rate_gas << " kg/s\nTemperature " << T_Inlet_gas << " K\nMassFraction ";

		bool isFirst = true; // to track the written elements
		for (unsigned int i = 1; i <= thermodynamicsMapGas.NumberOfSpecies(); i++)
		{
			if (omega_Inlet_gas[i] != 0.)
			{
				if (isFirst)
				{
					o << std::setw(8) << v1[i - 1] << " " << std::setw(18) << omega_Inlet_gas[i];
					isFirst = false;
				}
				else
				{
					o << std::endl
					  << std::setw(21) << v1[i - 1] << " " << std::setw(18) << omega_Inlet_gas[i];
				}
			}
		}
		o << ";";
		o << "\n\nMassFlowRateSolid " << mass_flow_rate_solid << " kg/s\nMassFractionSolid ";

		isFirst = true;
		for (unsigned int i = 1; i <= thermodynamicsMapSolid.number_of_solid_species(); i++)
		{
			if (omega_Inlet_solid[i] != 0.)
			{
				if (isFirst)
				{
					o << std::setw(8) << v2[i - 1 + thermodynamicsMapSolid.number_of_gas_species()]
					  << " " << std::setw(18) << omega_Inlet_solid[i];
					isFirst = false;
				}
				else
				{
					o << std::endl
					  << std::setw(26) << v2[i - 1 + thermodynamicsMapSolid.number_of_gas_species()]
					  << " " << std::setw(18) << omega_Inlet_solid[i];
				}
			}
		}
		o << ";\n//\n";

		// Stream 3 Guess (spsr outlet)
		// Note: In guess streams, the mass fraction vectors are std, while in feed streams, they are OSpp vectors.
		// Beware about the vector indices!!
		o << "@Stream 3\nPhase Mix\nMassFlowRate " << mass_flow_rate_gas + f_devol * mass_flow_rate_solid << " kg/s\nTemperature " << T_Inlet_gas << " K\nMassFraction ";

		isFirst = true; // to track the written elements
		for (unsigned int i = 0; i < thermodynamicsMapGas.NumberOfSpecies(); i++)
		{
			if (omegaG_guess[i] != 0.)
			{
				if (isFirst)
				{
					o << std::setw(8) << v1[i] << " " << std::setw(18) << omegaG_guess[i];
					isFirst = false;
				}
				else
				{
					o << std::endl
					  << std::setw(21) << v1[i] << " " << std::setw(18) << omegaG_guess[i];
				}
			}
		}
		o << ";";
		o << "\n\nMassFlowRateSolid " << mass_flow_rate_solid * (1 - f_devol) << " kg/s\nMassFractionSolid ";

		isFirst = true;
		for (unsigned int i = 0; i < thermodynamicsMapSolid.number_of_solid_species(); i++)
		{
			if (omegaS_guess[i] != 0.)
			{
				if (isFirst)
				{
					o << std::setw(8) << v2[i + thermodynamicsMapSolid.number_of_gas_species()]
					  << " " << std::setw(18) << omegaS_guess[i];
					isFirst = false;
				}
				else
				{
					o << std::endl
					  << std::setw(26) << v2[i + thermodynamicsMapSolid.number_of_gas_species()]
					  << " " << std::setw(18) << omegaS_guess[i];
				}
			}
		}
		o << ";\n//\n";

		o.close();
	}

	void InputGenerator::RN_Bubble()
	{

		// ------------------------------------------------------------------------------------------- //
		//                                     Estimate parameters (tau and sr)            		       //
		// ------------------------------------------------------------------------------------------- //
		Ac_bed = pow(diameter_bed, 2) * pi / 4; // Cross-sectional area of bed

		double rho_gas, f_devol, mu_gas;
		std::vector<double> omegaG_guess;
		std::vector<double> omegaS_guess;

		CrudeGuess(rho_gas, mu_gas, f_devol, omegaG_guess, omegaS_guess);

		if (v_bed == -1)																		// if bed velocity is not defined by user
			v_bed = ((mass_flow_rate_gas + f_devol * mass_flow_rate_solid) / rho_gas) / Ac_bed; // Gas velocity inside the bed
		// Should I take the average of feed gas and total gas (after devol.) velocities? Because only than I get the same results

		double Hex, del, vmf;
		GetH_and_del(Hex, del, vmf, rho_gas, mu_gas);

		double Ac_bubble = Ac_bed * del;
		double Ac_dense = Ac_bed * (1 - del);

		tau_spsr = Hex / vmf;

		std::vector<double> tau_bubble(bubble_number, 0.);
		double h_bub = Hex / (2 * double(bubble_number));
		for (auto &t_bub : tau_bubble)
		{
			// Corrected Darton correlation with column-diameter cap (Paper 4 fix):
			// d_b = min(0.54 (u0-umf)^0.4 (z + 4 sqrt(A0))^0.8 / g^0.2, 0.6 D_bed)
			const double excess = std::max(v_bed - vmf, 0.);
			double d_bubble = Fluidization::darton_bubble_diameter_capped(excess, h_bub, A_hole, diameter_bed);
			double v_bubble = Fluidization::bubble_rise_velocity(excess, d_bubble);

			t_bub = (Hex / double(bubble_number)) / v_bubble;
			h_bub = h_bub + (Hex / double(bubble_number));
		}

		bubble_split1 = del;

		//	double Vbed=pi*Hex*pow(diameter_bed,2)/4;		//check here, eq 58 Mensi
		std::cout << "del: " << del << std::endl;
		//		std::cout<<"Void fraction at min fluidization: " << epsmf << std::endl;
		//		std::cout<<"dbub is: " << dbub << std::endl;
		std::cout << "Expanded bed height (m) is: " << Hex << std::endl;
		//		std::cout<<"Volume of bed (cm3) is: " << Vbed*1000000 << std::endl;
		std::cout << "A_hole(m2): " << A_hole << std::endl;
		// tau_spsr = Hex/v_bed;

		std::cout << "tau_spsr(s): " << tau_spsr << std::endl;
		std::cout << "Bottom-to-top tau_bubble: \n";
		for (auto t_bub : tau_bubble)
		{
			std::cout << t_bub << " - ";
		}
		std::cout << "\n";

		// For PFR (Freeboard + not fluidized portion of the bed) residence time
		double tau_pfr1 = (height_bed - Hex) / v_bed; // TODO: We need to check if expanded bed height exceeds total bed height

		double Ac_freeboard = pi * pow(diameter_freeboard, 2) / 4;
		double v_freeboard = (v_bed * Ac_bed) / Ac_freeboard; // Assumption: Same volumetric flowrate inside the bed and freeboard
		double tau_pfr2 = height_freeboard / v_freeboard;

		tau_pfr = tau_pfr1 + tau_pfr2;
		std::cout << "tau_pfr(s): " << tau_pfr << std::endl;
		std::cin.get();
		std::cin.get();

		// ------------------------------------------------------------------------------------------- //
		//                                     CreateInputRN			                 		       //
		// ------------------------------------------------------------------------------------------- //

		std::ofstream o("inputRN.dic", std::ios_base::ate);
		o << std::setprecision(14);
		o << std::fixed;
		// General Options
		o << "@GeneralOptions\nSystemPressure " << P_Pa_Inlet << " Pa\nSolidDensity " << rho_solid << " kg/m3\nTearStream automatic\n//\n"
		  << std::endl;

		// Splitter S1
		o << "@Splitter S1\nOutlet_stream 3," << bubble_split1 << "\n"
		  << std::setw(14) << "" << "4," << 1 - bubble_split1 << ";\nInlet_stream 2\n//\n"
		  << std::endl;

		// Mixer M1
		o << "@Mixer M1\nEnergy Isothermal\nTemperature " << T_Inlet_gas
		  << " K\nInlet_stream 1,3,10;\nOutlet_stream 5\n//\n"
		  << std::endl;

		// Reactor R1 (spsr)
		o << "@Reactor R1\nType PSR\nPhase Mix\nEnergy Isothermal\nTemperature " << T_Inlet_gas << " K\nResidenceTime "
		  << tau_spsr << " s\nInlet_stream 5\nOutlet_stream 6\n//\n"
		  << std::endl;

		// Phase-splitter PS1
		o << "@Phase-splitter PS1\nInlet_stream 6\nOutlet_stream 7,Solid\n"
		  << std::setw(14) << "" << "8,Gas;\n//\n"
		  << std::endl;

		// Splitter S2
		// TODO: How to decide splitting ratio?
		o << "@Splitter S2\nOutlet_stream 9,0.01\n"
		  << std::setw(14) << "" << "10,0.99;\nInlet_stream 7\n//\n"
		  << std::endl;

		// Splitter S3
		// TODO: How to decide splitting ratio?
		o << "@Splitter S3\nOutlet_stream 12," << 1. / (double(bubble_number + 1));
		int stream_no = 20;
		for (int i = 0; i < bubble_number; i++)
		{
			o << "\n"
			  << std::setw(14) << stream_no << "," << 1. / (double(bubble_number) + 1.);
			stream_no += 1;
		}
		o << ";\nInlet_stream 8\n//\n"
		  << std::endl;

		// Mixer M2
		o << "@Mixer M2\nEnergy Isothermal\nTemperature " << T_Inlet_gas
		  << " K\nInlet_stream 4,20;\nOutlet_stream 30\n//\n"
		  << std::endl;

		// Other Bubble Mixers (M11, M12 ...)
		stream_no = 21;
		for (int i = 0; i < bubble_number - 1; i++)
		{
			o << "@Mixer M1" << i << "\nEnergy Isothermal\nTemperature " << T_Inlet_gas
			  << " K\nInlet_stream " << stream_no << "," << stream_no + 19 << ";\nOutlet_stream " << stream_no + 10 << "\n//\n"
			  << std::endl;
			stream_no += 1;
		}

		// Reactor R3 (bubble PFR 1)
		o << "@Reactor R3\nType PFR\nPhase Gas\nEnergy Isothermal\nTemperature " << T_Inlet_gas << " K\nResidenceTime "
		  << tau_bubble[0] << " s\nInlet_stream 30\nOutlet_stream 40\n//\n"
		  << std::endl;

		// Other Bubble PFRs
		for (int i = 1; i < bubble_number; i++)
		{
			o << "@Reactor R" << 3 + i << "\nType PFR\nPhase Gas\nEnergy Isothermal\nTemperature " << T_Inlet_gas << " K\nResidenceTime "
			  << tau_bubble[i] << " s\nInlet_stream " << 30 + i << "\nOutlet_stream " << 40 + i << "\n//\n"
			  << std::endl;
		}

		// Mixer M3
		o << "@Mixer M3\nEnergy Isothermal\nTemperature " << T_Inlet_gas
		  << " K\nInlet_stream 12," << 39 + bubble_number << ";\nOutlet_stream 15\n//\n"
		  << std::endl;

		// Reactor R2 (freeboard PFR)
		o << "@Reactor R2\nType PFR\nPhase Gas\nEnergy Isothermal\nTemperature " << T_Inlet_gas << " K\nResidenceTime "
		  << tau_pfr << " s\nInlet_stream 15\nOutlet_stream 16\n//\n"
		  << std::endl;

		// Stream 1 (Solid feed)
		std::vector<std::string> v2 = thermodynamicsMapSolid.NamesOfSpecies();

		o << "@Stream 1\nPhase Solid\nTemperature " << T_Inlet_gas << " K\nMassFlowRateSolid " << mass_flow_rate_solid
		  << " kg/s\nMassFractionSolid ";

		bool isFirst = true; // to track the written elements
		for (unsigned int i = 1; i <= thermodynamicsMapSolid.number_of_solid_species(); i++)
		{
			if (omega_Inlet_solid[i] != 0.)
			{
				if (isFirst)
				{
					o << std::setw(8) << v2[i - 1 + thermodynamicsMapSolid.number_of_gas_species()]
					  << std::setw(18) << omega_Inlet_solid[i];
					isFirst = false;
				}
				else
				{
					o << std::endl
					  << std::setw(26) << v2[i - 1 + thermodynamicsMapSolid.number_of_gas_species()]
					  << std::setw(18) << omega_Inlet_solid[i];
				}
			}
		}

		o << ";\n//\n";

		// Stream 2 (Gas feed)
		std::vector<std::string> v1 = thermodynamicsMapGas.NamesOfSpecies();
		o << "@Stream 2\nPhase Gas\nTemperature " << T_Inlet_gas << " K\nMassFlowRate " << mass_flow_rate_gas
		  << " kg/s\nMassFraction ";
		isFirst = true;
		for (unsigned int i = 1; i <= thermodynamicsMapGas.NumberOfSpecies(); i++)
		{
			if (omega_Inlet_gas[i] != 0.)
			{
				if (isFirst)
				{
					o << std::setw(8) << v1[i - 1] << std::setw(18) << omega_Inlet_gas[i];
					isFirst = false;
				}
				else
				{
					o << std::endl
					  << std::setw(21) << v1[i - 1] << std::setw(18) << omega_Inlet_gas[i];
				}
			}
		}
		o << ";\n//\n";

		// Stream 6 Guess (spsr outlet)
		// Note: In guess streams, the mass fraction vectors are std, while in feed streams, they are OSpp vectors.
		// Beware about the vector indices!!
		o << "@Stream 6\nPhase Mix\nMassFlowRate " << mass_flow_rate_gas + f_devol * mass_flow_rate_solid << " kg/s\nTemperature " << T_Inlet_gas << " K\nMassFraction ";

		isFirst = true; // to track the written elements
		for (unsigned int i = 0; i < thermodynamicsMapGas.NumberOfSpecies(); i++)
		{
			if (omegaG_guess[i] != 0.)
			{
				if (isFirst)
				{
					o << std::setw(8) << v1[i] << " " << std::setw(18) << omegaG_guess[i];
					isFirst = false;
				}
				else
				{
					o << std::endl
					  << std::setw(21) << v1[i] << " " << std::setw(18) << omegaG_guess[i];
				}
			}
		}
		o << ";";
		o << "\n\nMassFlowRateSolid " << mass_flow_rate_solid * (1 - f_devol) << " kg/s\nMassFractionSolid ";

		isFirst = true;
		for (unsigned int i = 0; i < thermodynamicsMapSolid.number_of_solid_species(); i++)
		{
			if (omegaS_guess[i] != 0.)
			{
				if (isFirst)
				{
					o << std::setw(8) << v2[i + thermodynamicsMapSolid.number_of_gas_species()]
					  << " " << std::setw(18) << omegaS_guess[i];
					isFirst = false;
				}
				else
				{
					o << std::endl
					  << std::setw(26) << v2[i + thermodynamicsMapSolid.number_of_gas_species()]
					  << " " << std::setw(18) << omegaS_guess[i];
				}
			}
		}
		o << ";\n//\n";
		o.close();
	}

	void InputGenerator::createRN()
	{
		if (bubble_number == 0)
		{
			RN_NoBubble();
		}
		else
		{
			RN_Bubble();
		}
	}

	void InputGenerator::CrudeGuess(double &rho_gas_, double &mu_gas_, double &f_devol_,
									std::vector<double> &omega_g_guess, std::vector<double> &omega_s_guess)
	{
		rho_gas_ = 0.26; // This is only an initial guess.Will use the value obtained after the initial guess spsr
		f_devol_ = 0.9;	 // This is only an initial guess.
						// Devolatilization amount: (kg devol. gas)/(kg biomass fed)
						// It is usually around 0.9 for woody biomass?
		double v_bed_guess;
		if (v_bed == -1)
			v_bed_guess = ((mass_flow_rate_gas + f_devol_ * mass_flow_rate_solid) / rho_gas_) / Ac_bed; // Gas velocity inside the bed
		else
			v_bed_guess = v_bed;

		double eps_guess = 0.42; // void fraction. Without flow (static condition), 0.40 is a good value to assume.
								 // At fluidization, it increases a bit.
								 // In Mensi's case studies, at min. fluidization, it was usually 0.415

		double H_guess = mass_bed / (Ac_bed * rho_particle * (1 - eps_guess));
		double tau_spsr_guess = H_guess / v_bed_guess;

		OpenSMOKE::ODE_Parameters ode_parameters;
		OpenSMOKE::SolidPerfectlyStirredReactor_Options solidPSR_options;

		solidPSR_options.SetVerboseVideo(false);
		solidPSR_options.SetVerboseASCIIFile(false);
		solidPSR_options.SetVerboseOutput(false);
		solidPSR_options.SetVerboseXMLFile(false);

		OpenSMOKE::SolidPerfectlyStirredReactor_Isothermal_ConstantPressure solidPSR(thermodynamicsMapGas, kineticsMapGas,
																					 thermodynamicsMapSolid, kineticsMapSolid,
																					 ode_parameters, solidPSR_options,
																					 T_Inlet_gas, P_Pa_Inlet, omega_Inlet_gas, omega_Inlet_solid, // initial conditions USE INLET_OMEGA (value at t = 0)
																					 mass_flow_rate_gas, mass_flow_rate_solid,
																					 T_Inlet_gas, P_Pa_Inlet, omega_Inlet_gas, omega_Inlet_solid, // inlet conditions: Tinlet is the working T of reactor for OpenMOKE!
																					 mass_flow_rate_gas, mass_flow_rate_solid,
																					 rho_solid, tau_spsr_guess, -1);
		solidPSR.Solve(1.e8);

		// double rhoG;
		double tau;
		double V;
		double moutG;
		double moutS;
		unsigned int N_species = thermodynamicsMapGas.NumberOfSpecies();
		unsigned int N_speciesS = thermodynamicsMapSolid.number_of_solid_species();
		OpenSMOKE::OpenSMOKEVectorDouble final_formation_ratesG(N_species);
		OpenSMOKE::OpenSMOKEVectorDouble final_formation_ratesStoG(N_speciesS);
		OpenSMOKE::OpenSMOKEVectorDouble final_formation_ratesS(N_species);
		OpenSMOKE::OpenSMOKEVectorDouble final_omegaG(N_species);
		OpenSMOKE::OpenSMOKEVectorDouble final_omegaS(N_speciesS);

		solidPSR.GetFinalResults(rho_gas_, moutG, moutS,
								 final_formation_ratesG, final_formation_ratesStoG, final_formation_ratesS,
								 final_omegaG, final_omegaS, tau, V);

		transportMap.SetTemperature(T_Inlet_gas);
		transportMap.SetPressure(P_Pa_Inlet);

		double MW = thermodynamicsMapGas.MolecularWeight_From_MassFractions(&final_omegaG[1]);
		OpenSMOKE::OpenSMOKEVectorDouble final_yG(N_species);
		thermodynamicsMapGas.MoleFractions_From_MassFractions(&final_yG[1], MW, &final_omegaG[1]);
		mu_gas_ = transportMap.DynamicViscosity(&final_yG[1]);
		f_devol_ = (moutG - mass_flow_rate_gas) / mass_flow_rate_solid;

		omega_g_guess.resize(N_species);
		omega_s_guess.resize(N_speciesS);

		final_omegaG.CopyTo(omega_g_guess.data());
		final_omegaS.CopyTo(omega_s_guess.data());

		std::cout << "Loni, transport check done. Viscosity: " << mu_gas_ << std::endl;
		std::cout << "Density: " << rho_gas_ << std::endl;
		std::cout << "MW: " << MW << std::endl;
		std::cout << "f_devol: " << f_devol_ << std::endl;
		std::cin.get();
		std::cin.get();
	}
	void InputGenerator::GetH_and_del(double &Hex, double &del, double &vmf, double rho_gas_, double mu_gas_)
	{

		double Vp = 4 * pi * pow(diameter_particle / 2, 3) / 3;
		double Sp = 4 * pi * pow(diameter_particle / 2, 2);

		double L = diameter_particle; // For spherical particles

		double Ar, Re, psi, dbub, rs, As, vbr, vb, epsmf, Hmf;

		Ar = g * (pow(L, 3)) * rho_gas_ * (rho_particle - rho_gas_) / (pow(mu_gas_, 2));

		//		if (diameter_particle<100e-6){
		Re = sqrt(pow(33.7, 2) + 0.0408 * Ar) - 33.7;
		//		}else if( diameter_particle>=100e-6){
		//			Re=sqrt(pow(28.7,2)+0.0494*Ar)-28.7;
		//		}

		vmf = Re * (mu_gas_ / (diameter_particle * rho_gas_));
		// vmf=0.033;
		std::cout << "vmf: " << vmf << std::endl;
		rs = pow((3 * Vp / (4 * pi)), 1.0 / 3.0);

		As = 4 * pi * pow(rs, 2);

		psi = As / Sp;

		epsmf = pow(1 / (14 * psi), 1.0 / 3.0);
		Hmf = mass_bed / (Ac_bed * rho_particle * (1 - epsmf));
		std::cout << "mass_bed: " << mass_bed << std::endl;
		std::cout << "Hmf: " << Hmf << std::endl;
		del = 0.5; // initial bubble fraction to start iteration

		Hex = Hmf / (1 - del);
		double Hold = Hex + 1;

		while (std::abs(Hold - Hex) > 0.000000001)
		{
			Hold = Hex;
			dbub = 0.54 * pow((v_bed - vmf), 0.4) * (Hex / 2 + 4 * sqrt(A_hole) * pow(g, -0.2));
			vbr = 0.711 * sqrt(g * dbub);
			vb = v_bed - vmf + vbr;

			del = (v_bed - vmf) / (vb - vmf);
			Hex = Hmf / (1 - del);
		}
	}

	// ===================================================================== //
	//  Catalytic Fluidized-Bed Reactor Network Generator                     //
	// ===================================================================== //

	void InputGenerator::ReadInputCatalyticFBR(std::string filename)
	{
		std::string main_dictionary_name_ = "CatalyticFluidizedBed";
		NetSMOKE::Grammar_CatalyticFluidizedBed grammar_CFBR;
		OpenSMOKE::OpenSMOKE_DictionaryManager dictionaries;
		dictionaries.ReadDictionariesFromFile(filename);
		dictionaries(main_dictionary_name_).SetGrammar(grammar_CFBR);

		// ---- Required: inlet gas ----
		{
			std::string name_of_inlet_gas_status_subdictionary;
			if (dictionaries(main_dictionary_name_).CheckOption("@InletStatusGas") == true)
				dictionaries(main_dictionary_name_).ReadDictionary("@InletStatusGas", name_of_inlet_gas_status_subdictionary);
			NetSMOKE::GetGasStatusFromDictionary(dictionaries(name_of_inlet_gas_status_subdictionary),
												 thermodynamicsMapGas, T_Inlet_gas, P_Pa_Inlet, omega_Inlet_gas);
		}

		// ---- Required: mass flow rate ----
		{
			double value;
			std::string units;
			dictionaries(main_dictionary_name_).ReadMeasure("@MassFlowRateGas", value, units);
			if (units == "kg/s")
				mass_flow_rate_gas = value;
			else if (units == "g/s")
				mass_flow_rate_gas = value / 1000.;
			else if (units == "kg/h")
				mass_flow_rate_gas = value / 3600.;
			else
				OpenSMOKE::FatalErrorMessage("Gas mass flowrate units not supported");
		}

		// ---- Required: bed geometry ----
		{
			double value;
			std::string units;
			dictionaries(main_dictionary_name_).ReadMeasure("@BedDiameter", value, units);
			if (units == "m")
				diameter_bed = value;
			else if (units == "cm")
				diameter_bed = value / 100.;
			else if (units == "mm")
				diameter_bed = value / 1000.;
			else
				OpenSMOKE::FatalErrorMessage("Bed diameter units not supported");
		}
		{
			double value;
			std::string units;
			dictionaries(main_dictionary_name_).ReadMeasure("@BedHeight", value, units);
			if (units == "m")
				height_bed = value;
			else if (units == "cm")
				height_bed = value / 100.;
			else if (units == "mm")
				height_bed = value / 1000.;
			else
				OpenSMOKE::FatalErrorMessage("Bed height units not supported");
		}

		// ---- Required: particle properties ----
		{
			double value;
			std::string units;
			dictionaries(main_dictionary_name_).ReadMeasure("@ParticleDiameter", value, units);
			if (units == "m")
				diameter_particle = value;
			else if (units == "mm")
				diameter_particle = value / 1000.;
			else if (units == "um")
				diameter_particle = value / 1000000.;
			else
				OpenSMOKE::FatalErrorMessage("Particle diameter units not supported");
		}
		{
			double value;
			std::string units;
			dictionaries(main_dictionary_name_).ReadMeasure("@ParticleDensity", value, units);
			if (units == "kg/m3")
				rho_particle = value;
			else if (units == "g/cm3")
				rho_particle = value * 1000.;
			else if (units == "kg/L" || units == "kg/l")
				rho_particle = value * 1000.;
			else
				OpenSMOKE::FatalErrorMessage("Particle density units not supported");
		}

		// ---- Required: catalyst + temperature ----
		{
			double value;
			std::string units;
			dictionaries(main_dictionary_name_).ReadMeasure("@CatalystMass", value, units);
			if (units == "kg")
				catalyst_mass = value;
			else if (units == "g")
				catalyst_mass = value / 1000.;
			else
				OpenSMOKE::FatalErrorMessage("Catalyst mass units not supported");
		}
		{
			double value;
			std::string units;
			dictionaries(main_dictionary_name_).ReadMeasure("@BedTemperature", value, units);
			if (units == "K")
				T_bed = value;
			else if (units == "C")
				T_bed = value + 273.15;
			else
				OpenSMOKE::FatalErrorMessage("Temperature units not supported");
		}

		// ---- Optional ----
		if (dictionaries(main_dictionary_name_).CheckOption("@SuperficialVelocity") == true)
		{
			double value;
			std::string units;
			dictionaries(main_dictionary_name_).ReadMeasure("@SuperficialVelocity", value, units);
			if (units == "m/s")
				v_bed = value;
			else
				OpenSMOKE::FatalErrorMessage("Velocity units not supported");
		}

		if (dictionaries(main_dictionary_name_).CheckOption("@FreeboardDiameter") == true)
		{
			double value;
			std::string units;
			dictionaries(main_dictionary_name_).ReadMeasure("@FreeboardDiameter", value, units);
			if (units == "m")
				diameter_freeboard = value;
			else if (units == "cm")
				diameter_freeboard = value / 100.;
			else if (units == "mm")
				diameter_freeboard = value / 1000.;
		}
		else
		{
			diameter_freeboard = diameter_bed;
		}

		if (dictionaries(main_dictionary_name_).CheckOption("@FreeboardHeight") == true)
		{
			double value;
			std::string units;
			dictionaries(main_dictionary_name_).ReadMeasure("@FreeboardHeight", value, units);
			if (units == "m")
				height_freeboard = value;
			else if (units == "cm")
				height_freeboard = value / 100.;
			else if (units == "mm")
				height_freeboard = value / 1000.;
		}
		else
		{
			height_freeboard = 0.;
		}

		if (dictionaries(main_dictionary_name_).CheckOption("@BubbleNumber") == true)
		{
			dictionaries(main_dictionary_name_).ReadInt("@BubbleNumber", bubble_number);
			if (bubble_number < 1 || bubble_number > 20)
				OpenSMOKE::FatalErrorMessage("BubbleNumber must be between 1 and 20");
		}
		else
		{
			bubble_number = 5;
		}

		if (dictionaries(main_dictionary_name_).CheckOption("@ActiveAreaPerMass") == true)
		{
			double value;
			std::string units;
			dictionaries(main_dictionary_name_).ReadMeasure("@ActiveAreaPerMass", value, units);
			if (units == "m2/kg")
				active_area_per_mass = value;
			else if (units == "m2/g")
				active_area_per_mass = value * 1000.;
			else
				OpenSMOKE::FatalErrorMessage("ActiveAreaPerMass units not supported");
		}

		if (dictionaries(main_dictionary_name_).CheckOption("@SplashCatalystFraction") == true)
			dictionaries(main_dictionary_name_).ReadDouble("@SplashCatalystFraction", splash_catalyst_fraction);

		if (dictionaries(main_dictionary_name_).CheckOption("@WakeRecycleFraction") == true)
			dictionaries(main_dictionary_name_).ReadDouble("@WakeRecycleFraction", wake_recycle_fraction);

		if (dictionaries(main_dictionary_name_).CheckOption("@VoidageMinFluid") == true)
			dictionaries(main_dictionary_name_).ReadDouble("@VoidageMinFluid", voidage_mf);

		if (dictionaries(main_dictionary_name_).CheckOption("@EmulsionVoidage") == true)
			dictionaries(main_dictionary_name_).ReadDouble("@EmulsionVoidage", epsilon_e);

		if (dictionaries(main_dictionary_name_).CheckOption("@MinimumFluidizationVelocity") == true)
		{
			double value;
			std::string units;
			dictionaries(main_dictionary_name_).ReadMeasure("@MinimumFluidizationVelocity", value, units);
			if (units == "m/s")
				u_mf_override = value;
			else
				OpenSMOKE::FatalErrorMessage("MinimumFluidizationVelocity units not supported (use m/s)");
		}

		if (dictionaries(main_dictionary_name_).CheckOption("@DryRunOnly") == true)
		{
			int dry_run_value = 0;
			dictionaries(main_dictionary_name_).ReadInt("@DryRunOnly", dry_run_value);
			dry_run_only = (dry_run_value != 0);
		}

		if (dictionaries(main_dictionary_name_).CheckOption("@DistributorHoleArea") == true)
		{
			double value;
			std::string units;
			dictionaries(main_dictionary_name_).ReadMeasure("@DistributorHoleArea", value, units);
			if (units == "m2")
				A_hole = value;
			else if (units == "cm2")
				A_hole = value / 10000.;
			else if (units == "mm2")
				A_hole = value / 1000000.;
		}

		if (dictionaries(main_dictionary_name_).CheckOption("@KbeFactor") == true)
			dictionaries(main_dictionary_name_).ReadDouble("@KbeFactor", kbe_factor);

		// Compute total catalytic area
		if (active_area_per_mass > 0.)
			catalytic_area_total = catalyst_mass * active_area_per_mass;

		// Bed cross-sectional area
		Ac_bed = pi * diameter_bed * diameter_bed / 4.;

		std::cout << "\n=== Catalytic FBR Input Summary ===" << std::endl;
		std::cout << "  T_bed = " << T_bed << " K, P = " << P_Pa_Inlet << " Pa" << std::endl;
		std::cout << "  m_gas = " << mass_flow_rate_gas << " kg/s" << std::endl;
		std::cout << "  D_bed = " << diameter_bed << " m, H_bed = " << height_bed << " m" << std::endl;
		std::cout << "  d_p = " << diameter_particle << " m, rho_p = " << rho_particle << " kg/m3" << std::endl;
		std::cout << "  Catalyst mass = " << catalyst_mass << " kg";
		if (catalytic_area_total > 0.)
			std::cout << ", total area = " << catalytic_area_total << " m2";
		std::cout << std::endl;
		std::cout << "  n_bubble = " << bubble_number;
		std::cout << ", splash fraction = " << splash_catalyst_fraction;
		std::cout << ", wake recycle = " << wake_recycle_fraction << std::endl;
	}

	void InputGenerator::ComputeCatalyticFBRParameters()
	{
		// ---- Step 1: Wen-Yu correlation for u_mf ----
		// Ar = g * d_p^3 * rho_g * (rho_p - rho_g) / mu_g^2
		transportMap.SetTemperature(T_bed);
		transportMap.SetPressure(P_Pa_Inlet);

		// Estimate gas density from ideal gas law using MW of feed
		double MW_feed = thermodynamicsMapGas.MolecularWeight_From_MassFractions(&omega_Inlet_gas[1]);
		double rho_gas = P_Pa_Inlet * MW_feed / (PhysicalConstants::R_J_kmol * T_bed);

		// Estimate viscosity from transport map
		unsigned int Ng = thermodynamicsMapGas.NumberOfSpecies();
		OpenSMOKE::OpenSMOKEVectorDouble y_feed(Ng);
		thermodynamicsMapGas.MoleFractions_From_MassFractions(&y_feed[1], MW_feed, &omega_Inlet_gas[1]);
		double mu_gas = transportMap.DynamicViscosity(&y_feed[1]);

		double Ar = Fluidization::archimedes(diameter_particle, rho_gas, rho_particle, mu_gas);

		// Wen-Yu: Re_mf = sqrt(33.7^2 + 0.0408*Ar) - 33.7
		double Re_mf = Fluidization::wen_yu_re_mf(Ar);
		u_mf = Fluidization::minimum_fluidization_velocity(Re_mf, mu_gas, diameter_particle, rho_gas);

		// Measured override (e.g. Yu et al. 2025 measured U_mf ~ 0.1 m/s for FCC fines,
		// far above the Wen-Yu estimate for 40-100 um particles)
		if (u_mf_override >= 0.)
		{
			std::cout << "  [Generator] u_mf override: " << u_mf << " -> " << u_mf_override << " m/s (measured)" << std::endl;
			u_mf = u_mf_override;
		}

		// Resolve an omitted velocity before selecting the hydrodynamic domain.
		if (v_bed < 0.)
			v_bed = mass_flow_rate_gas / (rho_gas * Ac_bed);

		// ---- Physical-domain gate: bubbling requires u0 > umf; equality has a
		// separate, non-bubbling limiting topology (no singular correlations). ----
		// (u0 - umf) appears in d_b = 0.54 (u0-umf)^0.4 (z + 4 sqrt(A0))^0.8 / g^0.2 and other
		// bubble quantities. At minimum fluidization the bubble phase disappears.
		// Below minimum fluidization there is no supported packed-bed closure here;
		// reject it deterministically instead of inventing a positive bubble velocity.
		if (!Fluidization::is_valid_bubbling_domain(v_bed, u_mf) &&
			!MinimumFluidizationLimit::applies(v_bed, u_mf))
		{
			std::cout << "[Generator] PHYSICAL_DOMAIN_REJECT: u0=" << v_bed
					  << " m/s, u_mf=" << u_mf << " m/s; the bubbling-bed (Darton) correlation "
					  << "requires finite, positive u0 and umf with u0 >= umf; equality uses the incipient-fluidization limit." << std::endl;
			OpenSMOKE::FatalErrorMessage("SuperficialVelocity (u0) must be finite, positive, and at least the minimum fluidization velocity (umf): u0 < umf is outside the supported fluidized-bed domain.");
		}

		// ---- Step 2: voidage at minimum fluidization and emulsion gas voidage ----
		if (voidage_mf < 0.)
		{
			// Estimate from sphericity correlation (for spherical particles psi ~ 1)
			voidage_mf = Fluidization::epsilon_mf_from_sphericity(Fluidization::kDefaultSphericity);
		}
		// The emulsion-phase gas voidage defaults to the minimum-fluidisation
		// voidage; it can be overridden with @EmulsionVoidage.
		if (epsilon_e < 0.)
			epsilon_e = voidage_mf;

		// Forced bed height (@BedHeight): when declared, use it directly as H_mf
		// instead of deriving H_mf from m/(A_c rho_p (1-eps_mf)). This keeps the
		// reported 20 cm bed height independent of the assumed particle density.
		if (height_bed > 0.)
			std::cout << "  [Generator] @BedHeight override: H_mf forced to " << height_bed
					  << " m (inventory-derived H_mf ignored)." << std::endl;

		if (MinimumFluidizationLimit::applies(v_bed, u_mf))
		{
			const double Ac_fb = pi * diameter_freeboard * diameter_freeboard / 4.;
			const auto limit = MinimumFluidizationLimit::compute(v_bed, u_mf, catalyst_mass,
																 Ac_bed, rho_particle, voidage_mf, epsilon_e, Ac_fb, height_freeboard, height_bed);
			H_mf = H_ex = limit.height;
			delta_bubble = bubble_split1 = 0.;
			tau_emulsion = limit.emulsion_residence_time;
			tau_freeboard = limit.freeboard_residence_time;
			tau_bubble_vec.clear();
			d_bubble_vec.clear();
			u_bubble_vec.clear();
			kbe_vec.clear();
			exchange_transfer_volume_vec.clear();
			std::cout << "[Generator] MINIMUM_FLUIDIZATION_LIMIT: u0=umf=" << u_mf
					  << " m/s; H_mf=" << H_mf << " m, tau_emulsion=" << tau_emulsion
					  << " s, tau_freeboard=" << tau_freeboard << " s; all feed and catalytic area="
					  << catalytic_area_total << " m2 retained; bubble/splash/wake topology absent." << std::endl;
			return;
		}

		// ---- Step 3: H_mf, expanded bed height, bubble fraction ----
		// Forced bed height (@BedHeight) takes precedence over the inventory-derived
		// H_mf = m/(A_c rho_p (1-eps_mf)).
		H_mf = (height_bed > 0.) ? height_bed
								 : Fluidization::bed_height_at_minimum_fluidization(catalyst_mass, Ac_bed, rho_particle, voidage_mf);

		// Superficial velocity
		if (v_bed < 0.)
			v_bed = mass_flow_rate_gas / (rho_gas * Ac_bed);

		const double excess_velocity = std::max(v_bed - u_mf, 0.);

		// Iterative solution for H_ex and delta (Zhu's method), now with the
		// corrected Darton form and the column-diameter cap applied AFTER the
		// uncapped bubble diameter has been computed.
		delta_bubble = 0.5;
		H_ex = H_mf / (1.0 - delta_bubble);
		double H_old = H_ex + 1.0;
		while (std::abs(H_old - H_ex) > 1e-9)
		{
			H_old = H_ex;
			double d_bub_mid = Fluidization::darton_bubble_diameter_capped(excess_velocity, H_ex / 2.0, A_hole, diameter_bed);
			double u_br = 0.711 * std::sqrt(g * d_bub_mid);
			double u_b = excess_velocity + u_br;
			if (excess_velocity > 0. && u_b > u_mf)
				delta_bubble = excess_velocity / (u_b - u_mf);
			else
				delta_bubble = 0.;
			H_ex = H_mf / (1.0 - std::max(delta_bubble, 0.));
		}

		// ---- Step 4: bubble discretization ----
		tau_bubble_vec.resize(bubble_number, 0.);
		d_bubble_vec.resize(bubble_number, 0.);
		u_bubble_vec.resize(bubble_number, 0.);
		kbe_vec.resize(bubble_number, 0.);
		exchange_transfer_volume_vec.resize(bubble_number, 0.);

		double dz = H_ex / double(bubble_number);
		const double bubble_phase_fraction = std::min(delta_bubble, 1. - 1.e-12);
		for (int i = 0; i < bubble_number; ++i)
		{
			double z_i = dz * (double(i) + 0.5); // mid-height of segment
			d_bubble_vec[i] = Fluidization::darton_bubble_diameter_capped(excess_velocity, z_i, A_hole, diameter_bed);
			u_bubble_vec[i] = Fluidization::bubble_rise_velocity(excess_velocity, d_bubble_vec[i]);
			tau_bubble_vec[i] = Fluidization::bubble_segment_residence_time(dz, u_bubble_vec[i]);

			// Kunii-Levenspiel K_be correlation: K_be = 4.5*(u_mf/d_b) + 5.85*(D^0.5 * g^0.25 / d_b^1.25)
			// Approximate D ~ mu_gas/rho_gas (gas-phase diffusivity ~ kinematic viscosity)
			double D_approx = mu_gas / rho_gas;
			double K_be = Fluidization::kunii_levenspiel_kbe(u_mf, d_bubble_vec[i], D_approx);
			kbe_vec[i] = kbe_factor * K_be; // [1/s]

			// Transfer volume of the bubble compartment = bubble-phase volume of the segment
			exchange_transfer_volume_vec[i] = Ac_bed * bubble_phase_fraction * dz;
		}

		// ---- Step 5: phase split and residence times ----
		double Q_e = u_mf * Ac_bed;			   // emulsion throughflow [m³/s]
		double Q_b = excess_velocity * Ac_bed; // bubble visible flow [m³/s]
		double Q_total = v_bed * Ac_bed;
		bubble_split1 = (Q_total > 0.) ? (Q_b / Q_total) : 0.; // fraction to bubble path

		// Emulsion residence time INCLUDING the emulsion gas voidage:
		// tau_e = epsilon_e * V_e / Q_e
		double V_emulsion = Ac_bed * H_ex * (1.0 - delta_bubble); // emulsion volume
		tau_emulsion = Fluidization::emulsion_residence_time(epsilon_e, V_emulsion, Q_e);

		// Freeboard residence time
		double Ac_fb = pi * diameter_freeboard * diameter_freeboard / 4.;
		double v_fb = (v_bed * Ac_bed) / Ac_fb;
		tau_freeboard = height_freeboard / v_fb;

		// ---- Diagnostic output ----
		std::cout << "\n=== Fluidization Parameters ===" << std::endl;
		std::cout << "  rho_gas = " << rho_gas << " kg/m3, mu_gas = " << mu_gas << " Pa·s" << std::endl;
		std::cout << "  Ar = " << Ar << ", Re_mf = " << Re_mf << std::endl;
		std::cout << "  u_mf = " << u_mf << " m/s, u_0 = " << v_bed << " m/s" << std::endl;
		std::cout << "  epsilon_mf = " << voidage_mf << ", epsilon_e = " << epsilon_e << std::endl;
		std::cout << "  H_mf = " << H_mf << " m, H_ex = " << H_ex << " m" << std::endl;
		std::cout << "  delta_bubble = " << delta_bubble << std::endl;
		std::cout << "  Q_e = " << Q_e << " m3/s, Q_b = " << Q_b << " m3/s" << std::endl;
		std::cout << "  tau_emulsion = " << tau_emulsion << " s" << std::endl;
		std::cout << "  tau_freeboard = " << tau_freeboard << " s" << std::endl;
		std::cout << "  Bubble split (fraction to bubble path) = " << bubble_split1 << std::endl;
		std::cout << "  Bubble segments:" << std::endl;
		for (int i = 0; i < bubble_number; ++i)
		{
			const double d_unc = Fluidization::darton_bubble_diameter_uncapped(excess_velocity, dz * (i + 0.5), A_hole);
			std::cout << "    [" << i << "] z~" << dz * (i + 0.5)
					  << " m, d_b_unc=" << d_unc
					  << " m, d_b=" << d_bubble_vec[i]
					  << " m, u_b=" << u_bubble_vec[i]
					  << " m/s, tau=" << tau_bubble_vec[i]
					  << " s, K_be=" << kbe_vec[i]
					  << " 1/s, V_seg=" << exchange_transfer_volume_vec[i] << " m3" << std::endl;
		}
	}

	void InputGenerator::GenerateCatalyticFBRNetwork()
	{
		// Compute all fluidization parameters
		ComputeCatalyticFBRParameters();

		if (MinimumFluidizationLimit::applies(v_bed, u_mf))
		{
			std::vector<double> fractions(thermodynamicsMapGas.NumberOfSpecies());
			for (unsigned int i = 0; i < fractions.size(); ++i)
				fractions[i] = omega_Inlet_gas[i + 1];
			std::ofstream limit_output("inputRN.dic", std::ios_base::trunc);
			if (!limit_output)
				OpenSMOKE::FatalErrorMessage("Cannot write incipient-fluidization inputRN.dic");
			const MinimumFluidizationLimit::Parameters limit{H_mf, tau_emulsion, tau_freeboard};
			MinimumFluidizationLimit::write_network(limit_output, limit, P_Pa_Inlet, T_bed,
													mass_flow_rate_gas, catalytic_area_total, thermodynamicsMapGas.NamesOfSpecies(), fractions);
			std::cout << "=== Incipient-fluidization network written to inputRN.dic ===" << std::endl;
			return;
		}

		std::ofstream o("inputRN.dic", std::ios_base::ate);
		o << std::setprecision(14) << std::fixed;

		// ---- Header ----
		o << "// Catalytic Fluidized-Bed Reactor Network (auto-generated)\n";
		o << "// " << bubble_number << " bubble PFRs, "
		  << (splash_catalyst_fraction > 0. ? "with" : "no") << " splash zone\n\n";

		// ---- General Options ----
		o << "@GeneralOptions {\n"
		  << "    SystemPressure    " << P_Pa_Inlet << " Pa\n"
		  << "    TearStream        automatic\n"
		  << "}\n\n";

		// ---- CHEMKIN PreProcessor block ----
		o << "@CHEMKIN_PreProcessor {\n"
		  << "    @Thermodynamics  chemistry/thermo.ckt;\n"
		  << "    @Transport       chemistry/transport.tra;\n"
		  << "    @Kinetics        chemistry/homogeneous.kin;\n"
		  << "    @Surface         chemistry/surface.kin;\n"
		  << "    @Output          kinetics;\n"
		  << "}\n\n";

		// ---- Solver Options ----
		o << "@SolverOptions {\n"
		  << "    @SolutionSequence  SEQSUB+;\n"
		  << "}\n\n";

		// ---- Stream numbering scheme ----
		//   1:  inlet feed gas
		//   2:  bubble-path gas (from S1)
		//   3:  emulsion-path gas (from S1)
		//   7:  emulsion gas to final combiner (from S2)
		//  10+i: S2 → exchanger i emulsion-side feed
		//  30+i: bubble mixer i outlet → exchanger i bubble-side inlet
		//  400+i: bubble PFR i outlet
		//  50:  emulsion mixer (M1) → emulsion sPSR (R1) inlet
		//  51:  emulsion sPSR (R1) outlet
		//  70:  final combiner (MF) outlet → splash or freeboard
		//  71:  splash sPSR outlet (if splash exists)
		//  72:  freeboard PFR outlet
		//  60:  wake recycle (emulsion to splash/emulsion mixer)
		//  80+i: exchanger i bubble-side outlet → bubble PFR i inlet
		//  300+i: exchanger i emulsion-side outlet → final combiner

		double Q_total = v_bed * Ac_bed;
		double Q_e = u_mf * Ac_bed;
		std::vector<std::string> v1 = thermodynamicsMapGas.NamesOfSpecies();

		// ===================================================================== //
		//  SPLITTERS                                                             //
		// ===================================================================== //

		// S1: Inlet splitter → bubble path (str 2) + emulsion path (str 3)
		o << "@Splitter S1 {\n"
		  << "    Outlet_stream  2," << bubble_split1 << "\n"
		  << "                   3," << (1.0 - bubble_split1) << ";\n"
		  << "    Inlet_stream   1\n"
		  << "}\n\n";

		// Emulsion-side participation streams for the bubble-emulsion exchangers.
		// Fraction of emulsion outlet gas sent to each bubble stage exchanger
		// (paired streams: each exchanger also receives the bubble-stage gas and
		// returns both streams with the concentration-driven transfer applied).
		double total_kbe_volume = 0.;
		for (int i = 0; i < bubble_number; ++i)
			total_kbe_volume += kbe_vec[i] * exchange_transfer_volume_vec[i];
		// Normalize K_be fractions so they sum to exchange_fraction (capped at 0.5)
		double exchange_fraction = std::min(0.5, total_kbe_volume / std::max(Q_e, 1.e-300));

		// S2: Emulsion outlet → final combiner (str 7) + exchanger emulsion feeds (str 10+i) + wake recycle
		{
			double remain = 1.0 - wake_recycle_fraction;
			double kbe_total_frac = std::min(0.3, exchange_fraction); // cap K_be at 30%
			double final_frac = remain - kbe_total_frac;
			if (final_frac < 0.3)
			{
				final_frac = 0.5;
				kbe_total_frac = remain - final_frac;
			}

			if (total_kbe_volume <= 0.) // no exchange
			{
				o << "@Splitter S2 {\n"
				  << "    Outlet_stream  7,1.0;\n"
				  << "    Inlet_stream   51\n"
				  << "}\n\n";
			}
			else
			{
				o << "@Splitter S2 {\n"
				  << "    Outlet_stream  7," << final_frac << "\n";
				for (int i = 0; i < bubble_number; ++i)
				{
					// weight each stage by its kbe*V contribution so the fractions sum to kbe_total_frac
					double frac_i = (kbe_vec[i] * exchange_transfer_volume_vec[i] / total_kbe_volume) * kbe_total_frac;
					const bool last = (i == bubble_number - 1) && (wake_recycle_fraction <= 0.);
					o << "                   " << (10 + i) << "," << frac_i << (last ? ";" : "") << "\n";
				}
				if (wake_recycle_fraction > 0.)
					o << "                   60," << wake_recycle_fraction << ";\n";
				o << "    Inlet_stream   51\n"
				  << "}\n\n";
			}
		}

		// ===================================================================== //
		//  MIXERS                                                                //
		// ===================================================================== //

		// M1: Emulsion inlet mixer — combines inlet stream 3 (and the wake recycle
		// stream when enabled). Bubble-emulsion species exchange is handled by the
		// explicit @Exchanger units, not by one-way convective splits.
		o << "@Mixer M1 {\n"
		  << "    Energy         Isothermal\n"
		  << "    Temperature    " << T_bed << " K\n"
		  << "    Inlet_stream   3";
		if (wake_recycle_fraction > 0.)
			o << ",60";
		o << ";\n"
		  << "    Outlet_stream  50\n"
		  << "}\n\n";

		// Bubble-path mixers (one before each bubble PFR; the exchanger sits between
		// the mixer and the PFR for each stage)
		// M2: first bubble mixer — stream 2 (from S1) only
		o << "@Mixer M2 {\n"
		  << "    Energy         Isothermal\n"
		  << "    Temperature    " << T_bed << " K\n"
		  << "    Inlet_stream   2;\n"
		  << "    Outlet_stream  30\n"
		  << "}\n\n";

		// M3, M4, ... intermediate bubble mixers
		for (int i = 1; i < bubble_number; ++i)
		{
			o << "@Mixer M" << (2 + i) << " {\n"
			  << "    Energy         Isothermal\n"
			  << "    Temperature    " << T_bed << " K\n"
			  << "    Inlet_stream   " << (400 + i - 1) << ";\n" // previous PFR outlet
			  << "    Outlet_stream  " << (30 + i) << "\n"
			  << "}\n\n";
		}

		// ===================================================================== //
		//  BUBBLE-EMULSION EXCHANGERS                                            //
		// ===================================================================== //
		// One exchanger per bubble stage, placed between the bubble mixer and the
		// bubble PFR. Species transfer: dN_j = K_be * V_seg * (c_bj - c_ej),
		// conservative by construction and zero for equal compositions.
		if (total_kbe_volume > 0.)
		{
			for (int i = 0; i < bubble_number; ++i)
			{
				o << "@Exchanger E" << (1 + i) << " {\n"
				  << "    Inlet_stream   " << (30 + i) << "," << (10 + i) << ";\n"
				  << "    Outlet_stream  " << (80 + i) << "," << (300 + i) << ";\n"
				  << "    Kbe            " << kbe_vec[i] << "\n"
				  << "    TransferVolume " << exchange_transfer_volume_vec[i] << " m3\n"
				  << "}\n\n";
			}
		}

		// Final combiner mixer: bubble outlet + emulsion outlets (main + exchanger returns) → stream 70
		// Mixers M1..M(1+bubble_number) are already used; name the combiner with the next free index.
		const std::string MF_name = "M" + std::to_string(2 + bubble_number);
		o << "@Mixer " << MF_name << " {\n"
		  << "    Energy         Isothermal\n"
		  << "    Temperature    " << T_bed << " K\n"
		  << "    Inlet_stream   7," << (400 + bubble_number - 1);
		if (total_kbe_volume > 0.)
		{
			for (int i = 0; i < bubble_number; ++i)
				o << "," << (300 + i);
		}
		o << ";\n"
		  << "    Outlet_stream  70\n"
		  << "}\n\n";

		// ===================================================================== //
		//  REACTORS                                                              //
		// ===================================================================== //

		// Emulsion sPSR (R1) — catalytic, contains the dominant catalyst fraction
		double area_emulsion = catalytic_area_total * (1.0 - splash_catalyst_fraction);
		double area_splash = catalytic_area_total * splash_catalyst_fraction;

		o << "@Reactor R1 {\n"
		  << "    Type           PSR\n"
		  << "    Phase          Catalytic\n"
		  << "    Energy         Isothermal\n"
		  << "    Temperature    " << T_bed << " K\n"
		  << "    ResidenceTime  " << tau_emulsion << " s\n";
		if (area_emulsion > 0.)
			o << "    Catalytic_area " << area_emulsion << "\n";
		o << "    Inlet_stream   50\n"
		  << "    Outlet_stream  51\n"
		  << "}\n\n";

		// Bubble PFRs — gas-only, in series (inlet = exchanger bubble-side outlet)
		for (int i = 0; i < bubble_number; ++i)
		{
			const int pfr_inlet = (total_kbe_volume > 0.) ? (80 + i) : (30 + i);
			o << "@Reactor R" << (2 + i) << " {\n"
			  << "    Type           PFR\n"
			  << "    Phase          Gas\n"
			  << "    Energy         Isothermal\n"
			  << "    Temperature    " << T_bed << " K\n"
			  << "    ResidenceTime  " << tau_bubble_vec[i] << " s\n"
			  << "    Inlet_stream   " << pfr_inlet << "\n"
			  << "    Outlet_stream  " << (400 + i) << "\n"
			  << "}\n\n";
		}

		// Splash sPSR — optional, dilute catalyst.
		// Reactors R1..R(1+bubble_number) are already used; splash and freeboard get the next free indices.
		const std::string RS_name = "R" + std::to_string(2 + bubble_number);
		const std::string RF_name = "R" + std::to_string(3 + bubble_number);
		int fb_inlet = 70;
		int fb_outlet = 72;
		if (splash_catalyst_fraction > 0. && area_splash > 0.)
		{
			double tau_splash = 0.1 * tau_emulsion;
			o << "@Reactor " << RS_name << " {\n"
			  << "    Type           PSR\n"
			  << "    Phase          Catalytic\n"
			  << "    Energy         Isothermal\n"
			  << "    Temperature    " << T_bed << " K\n"
			  << "    ResidenceTime  " << tau_splash << " s\n"
			  << "    Catalytic_area " << area_splash << "\n"
			  << "    Inlet_stream   70\n"
			  << "    Outlet_stream  71\n"
			  << "}\n\n";
			fb_inlet = 71;
		}

		// Freeboard PFR — gas-only
		o << "@Reactor " << RF_name << " {\n"
		  << "    Type           PFR\n"
		  << "    Phase          Gas\n"
		  << "    Energy         Isothermal\n"
		  << "    Temperature    " << T_bed << " K\n"
		  << "    ResidenceTime  " << tau_freeboard << " s\n"
		  << "    Inlet_stream   " << fb_inlet << "\n"
		  << "    Outlet_stream  " << fb_outlet << "\n"
		  << "}\n\n";

		// ===================================================================== //
		//  STREAMS                                                               //
		// ===================================================================== //

		// Stream 1: inlet gas feed
		o << "@Stream 1 {\n"
		  << "    Phase         Gas\n"
		  << "    Temperature   " << T_bed << " K\n"
		  << "    MassFlowRate  " << mass_flow_rate_gas << " kg/s\n"
		  << "    MassFraction  ";
		{
			bool isFirst = true;
			for (unsigned int i = 1; i <= thermodynamicsMapGas.NumberOfSpecies(); ++i)
			{
				if (omega_Inlet_gas[i] != 0.)
				{
					if (isFirst)
					{
						o << std::setw(8) << v1[i - 1] << " " << std::setw(18) << omega_Inlet_gas[i];
						isFirst = false;
					}
					else
					{
						o << "\n"
						  << std::setw(21) << v1[i - 1] << " " << std::setw(18) << omega_Inlet_gas[i];
					}
				}
			}
		}
		o << ";\n}\n\n";

		// Stream 2 (bubble path) and 3 (emulsion path) — guesses at inlet composition
		o << "@Stream 2 {\n"
		  << "    Phase         Gas\n"
		  << "    MassFlowRate  " << (mass_flow_rate_gas * bubble_split1) << " kg/s\n"
		  << "    Temperature   " << T_bed << " K\n"
		  << "}\n\n";

		o << "@Stream 3 {\n"
		  << "    Phase         Gas\n"
		  << "    MassFlowRate  " << (mass_flow_rate_gas * (1.0 - bubble_split1)) << " kg/s\n"
		  << "    Temperature   " << T_bed << " K\n"
		  << "}\n\n";

		// Exchanger emulsion-side feeds (streams 10-19)
		for (int i = 0; i < bubble_number; ++i)
		{
			o << "@Stream " << (10 + i) << " {\n"
			  << "    Phase         Gas\n"
			  << "    Temperature   " << T_bed << " K\n"
			  << "}\n\n";
		}

		// Bubble mixer outlets → exchanger bubble-side inlets (streams 30-39)
		for (int i = 0; i < bubble_number; ++i)
		{
			o << "@Stream " << (30 + i) << " {\n"
			  << "    Phase         Gas\n"
			  << "    Temperature   " << T_bed << " K\n"
			  << "}\n\n";
		}

		// Exchanger outlets (bubble side 80-99, emulsion side 90-109)
		if (total_kbe_volume > 0.)
		{
			for (int i = 0; i < bubble_number; ++i)
			{
				o << "@Stream " << (80 + i) << " {\n"
				  << "    Phase         Gas\n"
				  << "    Temperature   " << T_bed << " K\n"
				  << "}\n\n";
				o << "@Stream " << (300 + i) << " {\n"
				  << "    Phase         Gas\n"
				  << "    Temperature   " << T_bed << " K\n"
				  << "}\n\n";
			}
		}

		// Bubble PFR outlets (streams 40-59)
		for (int i = 0; i < bubble_number; ++i)
		{
			o << "@Stream " << (400 + i) << " {\n"
			  << "    Phase         Gas\n"
			  << "    Temperature   " << T_bed << " K\n"
			  << "}\n\n";
		}

		// Emulsion streams
		o << "@Stream 50 {\n"
		  << "    Phase         Gas\n"
		  << "    Temperature   " << T_bed << " K\n"
		  << "}\n\n";

		o << "@Stream 51 {\n"
		  << "    Phase         Gas\n"
		  << "    Temperature   " << T_bed << " K\n"
		  << "}\n\n";

		// Post-emulsion streams
		o << "@Stream 7 {\n"
		  << "    Phase         Gas\n"
		  << "    Temperature   " << T_bed << " K\n"
		  << "}\n\n";

		o << "@Stream 70 {\n"
		  << "    Phase         Gas\n"
		  << "    Temperature   " << T_bed << " K\n"
		  << "}\n\n";

		if (splash_catalyst_fraction > 0. && area_splash > 0.)
		{
			o << "@Stream 71 {\n"
			  << "    Phase         Gas\n"
			  << "    Temperature   " << T_bed << " K\n"
			  << "}\n\n";
		}

		o << "@Stream 72 {\n"
		  << "    Phase         Gas\n"
		  << "    Temperature   " << T_bed << " K\n"
		  << "}\n\n";

		if (wake_recycle_fraction > 0.)
		{
			o << "@Stream 60 {\n"
			  << "    Phase         Gas\n"
			  << "    Temperature   " << T_bed << " K\n"
			  << "}\n\n";
		}

		o.close();
		std::cout << "\n=== Catalytic FBR Network written to inputRN.dic ===\n"
				  << std::endl;
	}

	void InputGenerator::createCatalyticRN(std::string filename)
	{
		ReadInputCatalyticFBR(filename);
		GenerateCatalyticFBRNetwork();
	}
}
