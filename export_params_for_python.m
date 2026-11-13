function export_params_for_python(filename)
%EXPORT_PARAMS_FOR_PYTHON  Vuelca tus parametros fisicos del workspace a aero2_params.json.
%   Ejecutalo despues de aero2_parameters; aero2_parameters_id;
if nargin < 1, filename = 'aero2_params.json'; end
names = {'Jp','Jy','Dp','Dy','Ksp','Kpp','Kpy','Kyp','Kyy','Dt'};
s = struct();
for i = 1:numel(names)
    if evalin('base', sprintf('exist(''%s'',''var'')', names{i}))
        s.(names{i}) = double(evalin('base', names{i}));
    else
        warning('Variable %s no existe en el workspace: Python usara su valor por defecto.', names{i});
    end
end
% Cambia a true si activas los Manual Switch de acoplamiento en el subsistema de la planta
s.coupling = false;
fid = fopen(filename,'w'); fwrite(fid, jsonencode(s,'PrettyPrint',true), 'char'); fclose(fid);
fprintf('Parametros escritos en %s\n', filename);
end
