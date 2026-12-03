function in = rl_live_hook(in, file, every, action_set)
persistent n
if isempty(n), n = 0; end
n = n + 1;
if mod(n-1, every) == 0
    try
        ag   = evalin('base','agent');
        meta = struct('episodio_entrenamiento', n, 'hora', char(datetime('now','Format','HH:mm:ss')));
        export_agent_for_python(ag, file, action_set, meta);
    catch ME
        warning('rl_live_hook: no se pudo exportar (%s)', ME.message);
    end
end
end
