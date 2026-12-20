% Configuracion del servidor
puerto = 5000;

server = tcpserver("0.0.0.0", puerto);

disp("Servidor TCP iniciado");

% Coordenadas iniciales de prueba
lat = 37.3891;
lon = -5.9845;
alt = 10.0;

% Bucle externo: permite que Docker se desconecte y vuelva a conectarse
while true

    disp("Esperando conexion desde Docker...");

    % Esperar hasta que se conecte Docker
    while ~server.Connected
        pause(0.1);
    end

    disp("Docker conectado correctamente");

    % Enviar coordenadas continuamente mientras haya cliente
    while server.Connected

        % Simulamos un pequeno desplazamiento
        lat = lat + 0.000001;
        lon = lon + 0.000001;

        % Crear mensaje
        mensaje = sprintf("%.8f,%.8f,%.2f\n", ...
            lat, lon, alt);

        % Enviar mediante TCP (si falla, se vuelve a esperar conexion)
        try
            write(server, uint8(char(mensaje)), "uint8");
        catch ME
            warning("Error al enviar: %s", ME.message);
            break;
        end

        fprintf("GPS enviado: %s", mensaje);

        pause(0.1);
    end

    disp("Docker desconectado");
end

% Nota: si detienes el script con Ctrl+C, ejecuta "clear server"
% para liberar el puerto 5000 antes de volver a lanzarlo.