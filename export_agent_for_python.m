function export_agent_for_python(agent, filename, action_set, meta)
if nargin < 4, meta = struct(); end
critic = getCritic(agent);
net    = getModel(critic);
assert(isa(net,'dlnetwork'), 'getModel no devolvio un dlnetwork; usa R2022a o posterior.');
learn  = net.Learnables;
layers = {};
for i = 1:numel(net.Layers)
    L = net.Layers(i);
    if isa(L,'nnet.cnn.layer.FullyConnectedLayer')
        mW = learn.Layer == string(L.Name) & learn.Parameter == "Weights";
        mB = learn.Layer == string(L.Name) & learn.Parameter == "Bias";
        W = double(gather(extractdata(learn.Value{mW})));
        b = double(gather(extractdata(learn.Value{mB})));
        layers{end+1} = struct('type','fc','W',W,'b',b(:));
    elseif isa(L,'nnet.cnn.layer.ReLULayer')
        layers{end+1} = struct('type','relu');
    elseif isa(L,'nnet.cnn.layer.TanhLayer')
        layers{end+1} = struct('type','tanh');
    elseif isa(L,'nnet.cnn.layer.FeatureInputLayer')
        if ~strcmpi(string(L.Normalization),"none")
            warning('La capa de entrada usa normalizacion "%s": Python NO la aplica.', L.Normalization);
        end
    else
        error('Capa no soportada para exportar: %s (%s)', L.Name, class(L));
    end
end
out = struct('layers',{layers}, 'action_set',action_set, 'meta',meta);
tmp = [tempname(pwd) '.json'];
fid = fopen(tmp,'w'); fwrite(fid, jsonencode(out), 'char'); fclose(fid);
movefile(tmp, filename, 'f');
end
