function in = rl_live_hook(in, file, every, action_set)
%RL_LIVE_HOOK  Para usar como env.ResetFcn: exporta la red al inicio de cada episodio.
%   env.ResetFcn = @(in) rl_live_hook(in, 'live_policy.json', 1, action_set);
persistent n
if isempty(n), n = 0; end
n = n + 1;
if mod(n-1, every) == 0
    try
        ag   = evalin('base','agent');            % el agente es un handle: se actualiza durante train()
        meta = struct('episodio_entrenamiento', n, 'hora', char(datetime('now','Format','HH:mm:ss')));
        export_agent_for_python(ag, file, action_set, meta);
    catch ME
        warning('rl_live_hook: no se pudo exportar (%s)', ME.message);
    end
end
end
