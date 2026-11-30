function run_figures_4_5_6(fig)
%RUN_FIGURES_4_5_6 Generate Figures 4, 5, or 6 as PNG.
%
%   run_figures_4_5_6(4)  -> Fed Chair Speech
%   run_figures_4_5_6(5)  -> Bloomberg calendar interviews
%   run_figures_4_5_6(6)  -> FOMC Minutes
%
%   Inputs and estimation data use Data/figure3_6/; images are written to
%   Figures/figure<N>/, relative to the package root.
%
%   Estimation is deterministic: the starting point is inv(chol(cov(Y)))
%   with no random perturbation, so no seed is required.
%
%   Depends: nlogl_iidstudent_Wzn.m (-> kr.m) from Code/common/matlab,
%            plot_resp.m from this directory.

switch fig
    case 4
        data_file = "reg_chair_speeches.csv";
    case 5
        data_file = "reg_interviews.csv";
    case 6
        data_file = "reg_minutes.csv";
    otherwise
        error("fig must be 4 (speeches), 5 (calendar interviews), or 6 (Minutes).");
end

scriptDir = fileparts(mfilename("fullpath"));
packageRoot = fileparts(fileparts(scriptDir));
addpath(fullfile(packageRoot, "Code", "common", "matlab"));

dataPath = fullfile(packageRoot, "Data", "figure3_6", data_file);
figDir = fullfile(packageRoot, "Figures", sprintf("figure%d", fig));
dataOutDir = fullfile(packageRoot, "Data", "figure3_6");
if ~exist(figDir, "dir"), mkdir(figDir); end
if ~exist(dataOutDir, "dir"), mkdir(dataOutDir); end

ttab = readtimetable(dataPath);
ttab.date.Format = "uuuu-MM-dd";

ynames = ["TFUT02", "SP500"];
ymaturities = [2 NaN];

if any(~isfinite(ttab{:, ynames}), "all")
    error("Figure inputs are incomplete; inspect Data/figure3_6/input_readiness.csv.");
end

Y = ttab{:, ynames};
[T, N] = size(Y);

options = optimoptions("fmincon");
options.Display = "iter";
options.MaxFunctionEvaluations = 1e4 * N^2;
options.OptimalityTolerance = 1e-9;
options.FunctionTolerance = 1e-12;
options.StepTolerance = 1e-12;
options.MaxIterations = 2000;
options.Algorithm = "trust-region-reflective";
options.SpecifyObjectiveGradient = true;

A = []; b = []; Aeq = []; beq = [];
lb = [repmat(-Inf, N^2, 1); repmat(0, N, 1)];
ub = []; nonlcon = [];

W = inv(chol(cov(Y)));
par0 = [W(:); repmat(log(3), N, 1)];

fun = @(par) nlogl_iidstudent_Wzn(Y, reshape(par(1:N^2), N, N), par(N^2+1:end));
[parmaxlik, fval, firstExitflag, firstOutput, ~, ~, hessian] = fmincon(fun, par0, A, b, Aeq, beq, lb, ub, nonlcon, options);

W = reshape(parmaxlik(1:N^2), N, N);
C = inv(W);
v = exp(parmaxlik(N^2+1:end));

P = diag(sign(mean(C(:, ~isnan(ymaturities)), 2)));
idx = nan(1, N);
temp = abs(C);
for n = 1:N
    [~, i] = max(temp(:, n));
    idx(n) = i;
    temp(i, :) = -inf;
end
P = P(idx, :);

Wnormalized = W * P';
vnormalized = abs(P) * v;
par0 = [Wnormalized(:); log(vnormalized)];
[parmaxlik, fval, exitflag, optimizerOutput, ~, gradient, hessian] = fmincon(fun, par0, A, b, Aeq, beq, lb, ub, nonlcon, options);
hessian = full(hessian);

maxl.Y = Y;
maxl.ll = -fval;
maxl.parmaxlik = parmaxlik;
maxl.hessian = hessian;
maxl.first_exitflag = firstExitflag;
maxl.first_optimizer_output = firstOutput;
maxl.exitflag = exitflag;
maxl.optimizer_output = optimizerOutput;
maxl.gradient_inf_norm = norm(gradient, Inf);
maxl.v = exp(parmaxlik(N^2+1:end));
maxl.W = reshape(parmaxlik(1:N^2), N, N);
maxl.C = inv(maxl.W);
maxl.U = Y * maxl.W;
maxl.U1s = maxl.U ./ std(maxl.U);
maxl.C1s = diag(std(maxl.U)) * maxl.C;
maxl.vdec = (maxl.C1s.^2) ./ sum(maxl.C1s.^2);
temp = diag(diag(maxl.C(:, [1 1])));
maxl.C1bp = temp \ maxl.C;
maxl.U1bp = maxl.U * temp;

JacobianWC = -kron(maxl.W', maxl.W);
Jacobianzv = diag(maxl.v.^-1);
JacobianWCzv = blkdiag(JacobianWC, Jacobianzv);
asyvarCv = inv(JacobianWCzv' * hessian * JacobianWCzv);
asystdCv = sqrt(diag(asyvarCv));
Cstd = reshape(asystdCv(1:N^2), N, N);
maxl.asyvarCv = asyvarCv;
maxl.Cstd = Cstd;
maxl.hessian_rcond = rcond(hessian);
maxl.hessian_min_eigenvalue = min(eig((hessian + hessian') / 2));
maxl.ci_valid = isreal(asyvarCv) && all(isfinite(asyvarCv), "all") ...
    && all(diag(asyvarCv) >= 0) && maxl.hessian_min_eigenvalue > 0;
save(fullfile(dataOutDir, sprintf("figure%d_maxl.mat", fig)), "maxl");

Cm = maxl.C;
Cl = Cm - 2 * Cstd;
Cu = Cm + 2 * Cstd;

fh = plot_resp(diag(std(maxl.U)) * Cm, diag(std(maxl.U)) * Cl, ...
    diag(std(maxl.U)) * Cu, ymaturities, ...
    variableNames=ynames, RowLabels="u" + (1:N), showTitles=true);
switch fig
    case 4, label = "Chair speeches";
    case 5, label = "Calendar interviews";
    case 6, label = "Minutes";
end
sgtitle(sprintf("%s (N = %d)", label, T));

pngPath = fullfile(figDir, sprintf("figure%d_full.png", fig));
print(fh, pngPath, "-dpng", "-r300");
fprintf("wrote %s\n", pngPath);

% Close the figure so repeated calls in one MATLAB session do not accumulate
% open figures, which can invalidate the handle passed to print.
close(fh);

end
