%% 1. Limpieza y carga de parámetros físicos de la planta
clear; clc; clear rl_live_hook;
aero2_parameters;
aero2_parameters_id;
theta_lim = 45 * pi/180;
psi_lim = 60 * pi/180;

export_params_for_python('aero2_params.json');   % parametros reales para el visor Python

%% 2. Vincular el modelo de Simulink y el bloque del agente
mdl = 'aero2_rl_env'; % Modelo con integradores de acción incremental
agentBlk = [mdl, '/RL Agent'];

%% 3. Definición de espacios (Observaciones y Acciones Discretas Incrementales)
% Observaciones (Continuas): [theta, psi, theta_dot, psi_dot]
numObs = 4;
obsInfo = rlNumericSpec([numObs 1], ...
    'LowerLimit', [-pi; -pi; -15; -15], ...
    'UpperLimit', [ pi;  pi;  15;  15]);
obsInfo.Name = 'observations';

% Acciones (Discretas): Incrementos de voltaje Delta_u
% 3 niveles por motor para evitar chattering y permitir control fino
delta_v_levels = [-1.5, 0, 1.5];
[DVp_grid, DVy_grid] = ndgrid(delta_v_levels, delta_v_levels);
action_set = [DVp_grid(:), DVy_grid(:)]'; % Matriz 2x9 con combinaciones de incrementos

actInfo = rlFiniteSetSpec(num2cell(action_set, 1));
actInfo.Name = 'actions';

%% 4. Creación del entorno de Simulink
Ts = 0.002; % Tiempo de muestreo del Quanser Aero 2 (500 Hz)
env = rlSimulinkEnv(mdl, agentBlk, obsInfo, actInfo);
% Hook: exporta la red a JSON al inicio de cada episodio -> el visor Python la recarga en vivo
liveFile = 'live_policy.json';
env.ResetFcn = @(in) rl_live_hook(in, liveFile, 1, action_set);   % 1 = cada episodio

%% 5. Creación de la Red Neuronal Q (DQN)
% La capa de salida debe tener 9 neuronas (una para cada acción incremental)
numActions = length(actInfo.Elements);

qNetwork = [
    featureInputLayer(numObs, 'Normalization', 'none', 'Name', 'state')
    fullyConnectedLayer(64, 'Name', 'fc1')
    reluLayer('Name', 'relu1')
    fullyConnectedLayer(64, 'Name', 'fc2')
    reluLayer('Name', 'relu2')
    fullyConnectedLayer(numActions, 'Name', 'output')
];

% Representación del valor Q vectorial
qRepresentation = rlVectorQValueFunction(qNetwork, obsInfo, actInfo, ...
    'ObservationInputNames', 'state');

%% 6. Opciones del Agente DQN
agentOpts = rlDQNAgentOptions(...
    'SampleTime', Ts, ...
    'TargetUpdateFrequency', 100, ...         % Frecuencia de actualización red objetivo (C)
    'DiscountFactor', 0.99, ...               % Factor de descuento (gamma)
    'ExperienceBufferLength', 1e5, ...        % Capacidad del búfer (N)
    'MiniBatchSize', 128);                    % Tamaño del lote (B)

% Programa de exploración (Epsilon-greedy)
agentOpts.EpsilonGreedyExploration.Epsilon = 1.0;
agentOpts.EpsilonGreedyExploration.EpsilonDecay = 1e-4;
agentOpts.EpsilonGreedyExploration.EpsilonMin = 0.05;

% Optimizador de la red neuronal (Adam)
agentOpts.CriticOptimizerOptions.LearnRate = 1e-3;  % Tasa de aprendizaje (eta)
agentOpts.CriticOptimizerOptions.GradientThreshold = 1;

% Inicializar el agente DQN
agent = rlDQNAgent(qRepresentation, agentOpts);

%% 7. Opciones de Entrenamiento
trainOpts = rlTrainingOptions(...
    'MaxEpisodes', 1000, ...
    'MaxStepsPerEpisode', floor(5/Ts), ...    % 5 segundos por episodio (2500 pasos)
    'ScoreAveragingWindowLength', 20, ...
    'Plots', 'training-progress', ...
    'StopTrainingCriteria', 'AverageReward', ...
    'StopTrainingValue', -40, ...
    'SaveAgentCriteria', 'EpisodeReward', ...
    'SaveAgentValue', -50, ...
    'SaveAgentDirectory', 'savedAgents');

%% 8. Iniciar el Entrenamiento
disp('Iniciando entrenamiento con Deep Q-Learning (Acciones Incrementales)...');
trainingStats = train(agent, env, trainOpts);

%% 9. Guardar el agente final
save('agente_dqn_aero2_inc.mat', 'agent');
export_agent_for_python(agent, 'agent_policy.json', action_set);   % politica final para Python
disp('Entrenamiento finalizado.');