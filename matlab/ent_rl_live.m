clear; clc; clear rl_live_hook;
aero2_parameters;
aero2_parameters_id;
theta_lim = 45 * pi/180;
psi_lim = 60 * pi/180;

export_params_for_python('aero2_params.json');

mdl = 'aero2_rl_env';
agentBlk = [mdl, '/RL Agent'];

numObs = 4;
obsInfo = rlNumericSpec([numObs 1], ...
    'LowerLimit', [-pi; -pi; -15; -15], ...
    'UpperLimit', [ pi;  pi;  15;  15]);
obsInfo.Name = 'observations';

delta_v_levels = [-1.5, 0, 1.5];
[DVp_grid, DVy_grid] = ndgrid(delta_v_levels, delta_v_levels);
action_set = [DVp_grid(:), DVy_grid(:)]'; % Matriz 2x9 con combinaciones de incrementos

actInfo = rlFiniteSetSpec(num2cell(action_set, 1));
actInfo.Name = 'actions';

Ts = 0.002;
env = rlSimulinkEnv(mdl, agentBlk, obsInfo, actInfo);
liveFile = 'live_policy.json';
env.ResetFcn = @(in) rl_live_hook(in, liveFile, 1, action_set);

numActions = length(actInfo.Elements);

qNetwork = [
    featureInputLayer(numObs, 'Normalization', 'none', 'Name', 'state')
    fullyConnectedLayer(64, 'Name', 'fc1')
    reluLayer('Name', 'relu1')
    fullyConnectedLayer(64, 'Name', 'fc2')
    reluLayer('Name', 'relu2')
    fullyConnectedLayer(numActions, 'Name', 'output')
];

qRepresentation = rlVectorQValueFunction(qNetwork, obsInfo, actInfo, ...
    'ObservationInputNames', 'state');

agentOpts = rlDQNAgentOptions(...
    'SampleTime', Ts, ...
    'TargetUpdateFrequency', 100, ...
    'DiscountFactor', 0.99, ...
    'ExperienceBufferLength', 1e5, ...
    'MiniBatchSize', 128);

agentOpts.EpsilonGreedyExploration.Epsilon = 1.0;
agentOpts.EpsilonGreedyExploration.EpsilonDecay = 1e-4;
agentOpts.EpsilonGreedyExploration.EpsilonMin = 0.05;

agentOpts.CriticOptimizerOptions.LearnRate = 1e-3;
agentOpts.CriticOptimizerOptions.GradientThreshold = 1;

agent = rlDQNAgent(qRepresentation, agentOpts);

trainOpts = rlTrainingOptions(...
    'MaxEpisodes', 1000, ...
    'MaxStepsPerEpisode', floor(5/Ts), ...
    'ScoreAveragingWindowLength', 20, ...
    'Plots', 'training-progress', ...
    'StopTrainingCriteria', 'AverageReward', ...
    'StopTrainingValue', -40, ...
    'SaveAgentCriteria', 'EpisodeReward', ...
    'SaveAgentValue', -50, ...
    'SaveAgentDirectory', 'savedAgents');

disp('Iniciando entrenamiento con Deep Q-Learning (Acciones Incrementales)...');
trainingStats = train(agent, env, trainOpts);

save('agente_dqn_aero2_inc.mat', 'agent');
export_agent_for_python(agent, 'agent_policy.json', action_set);
disp('Entrenamiento finalizado.');
