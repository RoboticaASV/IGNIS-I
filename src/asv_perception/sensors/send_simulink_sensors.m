%% ENVIAR GPS E IMU DESDE SIMULINK A ROS 2

clearvars
clc

%% 1. Ejecutar simulacion
simOut = sim("fake_sensors");

%% 2. Obtener datos GPS
gps = simOut.get("gps_data");

gps_values = gps.Data;
gps_times = gps.Time;

%% 3. Obtener datos IMU
imu = simOut.get("imu_data");

imu_values = imu.Data;
imu_times = imu.Time;

% Comprobar dimensiones
assert(size(gps_values,2) == 3, ...
    "El GPS debe tener 3 componentes");

assert(size(imu_values,2) == 10, ...
    "La IMU debe tener 10 componentes");

%% 4. Crear servidor TCP
server = tcpserver("0.0.0.0", 5000);

disp("Esperando conexion desde Docker/ROS2...");

while ~server.Connected
    pause(0.1);
end

disp("Docker/ROS2 conectado correctamente");

%% 5. Preparar eventos ordenados por tiempo

% Unir tiempos de ambos sensores
event_times = [gps_times(:); imu_times(:)];

% Identificar sensor:
% 1 = GPS
% 2 = IMU
event_type = [
    ones(numel(gps_times),1);
    2*ones(numel(imu_times),1)
];

% Indice original de cada medicion
event_index = [
    (1:numel(gps_times))';
    (1:numel(imu_times))'
];

% Ordenar cronologicamente
[event_times, order] = sort(event_times);

event_type = event_type(order);
event_index = event_index(order);

%% 6. Enviar mediciones

for k = 1:numel(event_times)

    if ~server.Connected
        disp("Docker/ROS2 desconectado");
        break;
    end

    idx = event_index(k);

    if event_type(k) == 1

        % Mensaje GPS
        lat = gps_values(idx,1);
        lon = gps_values(idx,2);
        alt = gps_values(idx,3);

        mensaje = sprintf( ...
            "GPS,%.8f,%.8f,%.2f\n", ...
            lat, lon, alt);

    else

        % Mensaje IMU
        valores = imu_values(idx,:);

        mensaje = sprintf( ...
            "IMU,%.8f,%.8f,%.8f,%.8f,%.8f,%.8f,%.8f,%.8f,%.8f,%.8f\n", ...
            valores);

    end

    % Enviar por TCP
    write(server, uint8(char(mensaje)), "uint8");

    fprintf("%s", mensaje);

    % Respetar tiempo de simulacion
    if k < numel(event_times)

        dt = event_times(k+1) - event_times(k);

        pause(max(0,dt));

    end

end

disp("Transmision finalizada");

clear server