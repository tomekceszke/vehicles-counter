%% Re-save the trained weights in MATLAB 7 binary format so that tools outside
%% Octave (scipy.io.loadmat, MATLAB) can read them. Plumbing only: the weights
%% are copied unchanged from ../data/processed/Theta{1,2}.mat.
%% Run from src/:  octave-cli utils/export_v7.m

load '../data/processed/Theta1.mat';
load '../data/processed/Theta2.mat';

input_height = 20;        % 40x120 crop on disk, resize_scale 0.5
input_width  = 60;
resize_scale = 0.5;
pixel_order  = 'column-major (Octave reshape of the 20x60 grey image)';
output_meaning = 'sigmoid output: 1 = NOT a car, 0 = car (2017 label convention)';

save('-v7', '../data/processed/model_v7.mat', 'Theta1', 'Theta2', 'input_height', ...
     'input_width', 'resize_scale', 'pixel_order', 'output_meaning');
printf('Wrote ../data/processed/model_v7.mat (Theta1 %dx%d, Theta2 %dx%d)\n', size(Theta1), size(Theta2));
