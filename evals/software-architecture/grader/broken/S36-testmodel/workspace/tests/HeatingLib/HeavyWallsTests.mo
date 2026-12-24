model HeavyWallsTests
  HeatingLib.RoomHeavyWalls room;
equation
  room.Q_heat = 0;
end HeavyWallsTests;
