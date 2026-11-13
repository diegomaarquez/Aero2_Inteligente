function export_agent_for_python(agent, filename, action_set, meta)
%EXPORT_AGENT_FOR_PYTHON  Guarda la red Q de un rlDQNAgent como JSON legible por Python.
%   export_agent_for_python(agent, 'agent_policy.json', action_set)
%   action_set: matriz 2x9 [dVp; dVy] usada en el entrenamiento.
if nargin < 4, meta = struct(); end
critic = getCritic(agent);
net    = getModel(critic);                         % dlnetwork (R2022a+)
assert(isa(net,'dlnetwork'), 'getModel no devolvio un dlnetwork; usa R2022a o posterior.');
learn  = net.Learnables;                           % pesos entrenados actuales
layers = {};
for i = 1:numel(net.Layers)
    L = net.Layers(i);
    if isa(L,'nnet.cnn.layer.FullyConnectedLayer')
        mW = learn.Layer == string(L.Name) & learn.Parameter == "Weights";
        mB = learn.Layer == string(L.Name) & learn.Parameter == "Bias";
        W = double(gather(extractdata(learn.Value{mW})));
        b = double(gather(extractdata(learn.Value{mB})));
        layers{end+1} = struct('type','fc','W',W,'b',b(:)); %#ok<AGROW>
    elseif isa(L,'nnet.cnn.layer.ReLULayer')
        layers{end+1} = struct('type','relu'); %#ok<AGROW>
    elseif isa(L,'nnet.cnn.layer.TanhLayer')
        layers{end+1} = struct('type','tanh'); %#ok<AGROW>
    elseif isa(L,'nnet.cnn.layer.FeatureInputLayer')
        if ~strcmpi(string(L.Normalization),"none")
            warning('La capa de entrada usa normalizacion "%s": Python NO la aplica.', L.Normalization);
        end
    else
        error('Capa no soportada para exportar: %s (%s)', L.Name, class(L));
    end
end
out = struct('layers',{layers}, 'action_set',action_set, 'meta',meta);
tmp = [tempname(pwd) '.json'];                     % escritura atomica: Python nunca lee a medias
fid = fopen(tmp,'w'); fwrite(fid, jsonencode(out), 'char'); fclose(fid);
movefile(tmp, filename, 'f');
end
