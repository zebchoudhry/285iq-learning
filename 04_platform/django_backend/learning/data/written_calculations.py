"""
Original Physics calculation questions for the written-answer marker, written for 285IQ.
Same tuple format as written_biology.py. Method (M) and accuracy (A) marks. Teacher review needed before publishing.
"""
PHYSICS = [
 ("1.4", 2, 2, "A person has a mass of 60 kg. Calculate their weight. The gravitational field strength is 10 N/kg.",
  ["M1: Weight = mass x gravitational field strength (60 x 10)", "A1: 600 N"], ["Allow: 600 with the unit N"], "W = m g = 60 x 10 = 600 N."),
 ("1.3", 3, 3, "A car of mass 1000 kg travels at 20 m/s. Calculate its kinetic energy.",
  ["M1: Kinetic energy = 0.5 x mass x speed squared", "M1: 0.5 x 1000 x 20^2 (= 0.5 x 1000 x 400)", "A1: 200 000 J (200 kJ)"], [], "Ek = 0.5 x 1000 x 20^2 = 0.5 x 1000 x 400 = 200 000 J."),
 ("1.4", 3, 3, "A 2 kg book is lifted through a height of 5 m. Calculate the gravitational potential energy it gains. The gravitational field strength is 10 N/kg.",
  ["M1: Ep = mass x gravitational field strength x height", "M1: 2 x 10 x 5", "A1: 100 J"], [], "Ep = m g h = 2 x 10 x 5 = 100 J."),
 ("1.10", 2, 2, "A motor transfers 600 J of energy in 3 seconds. Calculate its power.",
  ["M1: Power = energy / time (600 / 3)", "A1: 200 W"], ["Allow: 200 with the unit W"], "P = E / t = 600 / 3 = 200 W."),
 ("2.2", 3, 3, "A current of 3 A flows through a resistor of resistance 4 ohms. Calculate the potential difference across the resistor.",
  ["M1: Potential difference = current x resistance", "M1: 3 x 4", "A1: 12 V"], [], "V = I R = 3 x 4 = 12 V."),
 ("2.7", 2, 2, "A device is connected to the 230 V mains and draws a current of 2 A. Calculate its power.",
  ["M1: Power = potential difference x current (230 x 2)", "A1: 460 W"], [], "P = V I = 230 x 2 = 460 W."),
 ("2.3", 2, 2, "A current of 0.5 A flows for 60 seconds. Calculate the charge that flows.",
  ["M1: Charge = current x time (0.5 x 60)", "A1: 30 C"], [], "Q = I t = 0.5 x 60 = 30 C."),
 ("6.1", 3, 3, "A sound wave has a frequency of 50 Hz and a wavelength of 6.8 m. Calculate the speed of the wave.",
  ["M1: Wave speed = frequency x wavelength", "M1: 50 x 6.8", "A1: 340 m/s"], [], "v = f x wavelength = 50 x 6.8 = 340 m/s."),
 ("3.2", 3, 3, "A metal block has a mass of 270 g and a volume of 100 cm3. Calculate its density in g/cm3.",
  ["M1: Density = mass / volume", "M1: 270 / 100", "A1: 2.7 g/cm3"], [], "density = 270 / 100 = 2.7 g/cm3."),
 ("5.5", 3, 3, "A spring has a spring constant of 20 N/m. Calculate the force needed to stretch it by 0.15 m.",
  ["M1: Force = spring constant x extension", "M1: 20 x 0.15", "A1: 3 N"], [], "F = k e = 20 x 0.15 = 3 N."),
 ("5.9", 3, 3, "A force of 500 N acts on an area of 0.25 m2. Calculate the pressure.",
  ["M1: Pressure = force / area", "M1: 500 / 0.25", "A1: 2000 Pa"], ["Allow: 2000 N/m2"], "p = F / A = 500 / 0.25 = 2000 Pa."),
 ("1.6", 4, 3, "Calculate the energy needed to heat 0.5 kg of water by 20 degrees C. The specific heat capacity of water is 4200 J/kg degrees C.",
  ["M1: Energy = mass x specific heat capacity x temperature change", "M1: 0.5 x 4200 x 20", "A1: 42 000 J"], [], "Energy = m c (change in temperature) = 0.5 x 4200 x 20 = 42 000 J."),
 ("5.13", 4, 4, "A car starts from rest and accelerates at 3 m/s2 over a distance of 24 m. Calculate its final speed.",
  ["M1: v^2 - u^2 = 2 a s", "M1: v^2 = 0 + 2 x 3 x 24", "M1: v^2 = 144", "A1: 12 m/s"], ["Allow: ft their v^2 for the last mark"], "v^2 = 2 x 3 x 24 = 144, so v = 12 m/s."),
 ("7.10", 4, 3, "A transformer has 1000 turns on its primary coil and 50 turns on its secondary coil. The primary potential difference is 230 V. Calculate the secondary potential difference.",
  ["M1: Vp / Vs = np / ns", "M1: Vs = 230 x 50 / 1000", "A1: 11.5 V"], [], "Vs = 230 x 50 / 1000 = 11.5 V."),
 ("5.7", 2, 2, "A force of 20 N acts at right angles to a spanner 0.3 m from the nut. Calculate the moment of the force.",
  ["M1: Moment = force x distance (20 x 0.3)", "A1: 6 N m"], ["Allow: 6 Nm"], "M = F d = 20 x 0.3 = 6 N m."),
]
SETS = {"physics": PHYSICS}
