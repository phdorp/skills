within HeatingLib.Rooms;
model RoomHeavyWalls "Lumped room air: stores heat, loses it into heavy walls that store it"
  parameter Real C(unit = "J/K") = HeatingLib.roomHeatCapacity "Heat capacity of the room air";
  parameter Real G_in(unit = "W/K") = 300 "Conductance from the room air to the wall";
  parameter Real G_out(unit = "W/K") = 300 "Conductance from the wall outdoors";
  parameter Real C_wall(unit = "J/K") = 1e7 "Heat capacity of the wall";
  parameter Interfaces.Temperature T_wall_start = 280.65 "Initial wall temperature";
  parameter Interfaces.Temperature T_amb = 273.15 "Outdoor temperature";
  parameter Interfaces.Temperature T_start = 288.15 "Initial room temperature";
  parameter Interfaces.Temperature T_comfort = 291.15 "Temperature below which the room is too cold";
  Interfaces.HeatFlowInput Q_heat "Heating power into the room";
  Interfaces.TemperatureOutput T "Room temperature";
  Interfaces.HeatFlowRate Q_loss "Heat flow from the room air into the walls";
  Interfaces.Temperature T_wall "Wall temperature";
  Real T_degC(unit = "degC") = T - 273.15 "Room temperature in degrees Celsius";
  Real E_heat(unit = "J", start = 0, fixed = true) "Heat supplied since the start";
  Real E_loss(unit = "J", start = 0, fixed = true) "Heat lost from the room air since the start";
  Real discomfort(unit = "K.s", start = 0, fixed = true) "Time integral of the shortfall below T_comfort";
  Real E_stored(unit = "J") = C * (T - T_start) "Heat stored in the room air since the start";
initial equation
  T = T_start;
  T_wall = T_wall_start;
equation
  C * der(T) = Q_heat - Q_loss;
  der(E_heat) = Q_heat;
  der(E_loss) = Q_loss;
  der(discomfort) = max(0, T_comfort - T);
  Q_loss = G_in * (T - T_wall);
  C_wall * der(T_wall) = Q_loss - G_out * (T_wall - T_amb);
end RoomHeavyWalls;
