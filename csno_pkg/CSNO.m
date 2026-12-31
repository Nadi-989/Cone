function [bestX, bestF, history] = CSNO(fobj, lb, ub, dim, N, maxFEs)
% CSNO  Cone Snail Optimizer (minimisation).
%   [bestX, bestF, history] = CSNO(fobj, lb, ub, dim, N, maxFEs)
%   fobj : handle, takes a 1-by-dim row vector and returns a scalar
%   lb, ub : scalars or 1-by-dim vectors;  N : population size (default 30)
%   maxFEs : budget of function evaluations (default 10000*dim)
% NOTE: direct translation of the Python reference implementation (csno.py).
%       It has not been executed by the authors' test scripts; verify it with demo_CSNO.m.
if nargin < 5 || isempty(N), N = 30; end
if nargin < 6 || isempty(maxFEs), maxFEs = 10000 * dim; end
c = 0.1; eliteFrac = 0.2;
if isscalar(lb), lb = lb * ones(1, dim); end
if isscalar(ub), ub = ub * ones(1, dim); end
X = repmat(lb, N, 1) + rand(N, dim) .* repmat(ub - lb, N, 1);          % Eq. (1)
F = zeros(N, 1);
for i = 1:N, F(i) = fobj(X(i, :)); end
fes = N; muF = 0.5; muCR = 0.5;
nE = max(2, round(eliteFrac * N));
history = min(F);
while fes < maxFEs
    tau = fes / maxFEs;
    [~, order] = sort(F);
    E = X(order(1:nE), :); centroid = mean(E, 1);
    op = randi(3, N, 1);                                               % one of three toxins
    dose = min(1, max(0.05, muF + 0.1 * tan(pi * (rand(N, 1) - 0.5)))); % Eq. (2), Cauchy
    depth = min(1, max(0, muCR + 0.1 * randn(N, 1)));
    U = X;
    for i = 1:N
        idx = randperm(N - 1, 3); idx = idx + (idx >= i);              % three different indices, none equal to i
        r1 = idx(1); r2 = idx(2); r3 = idx(3);
        switch op(i)
            case 1   % harpoon strike, Eq. (3)
                prey = E(randi(nE), :);
                V = X(i, :) + dose(i) * (prey - X(i, :)) + dose(i) * (X(r1, :) - X(r2, :));
            case 2   % net engulfment, Eq. (4)
                V = centroid + (1 - tau) * randn(1, dim) .* (X(i, :) - centroid) + tau * dose(i) * (X(r1, :) - X(r2, :));
            otherwise % chemical lure, Eq. (5)
                V = X(r1, :) + dose(i) * (X(r2, :) - X(r3, :));
        end
        mask = rand(1, dim) < depth(i); mask(randi(dim)) = true;       % Eq. (6)
        u = X(i, :); u(mask) = V(mask);
        lo = u < lb; hi = u > ub;                                      % bound repair
        u(lo) = (lb(lo) + X(i, lo)) / 2; u(hi) = (ub(hi) + X(i, hi)) / 2;
        U(i, :) = u;
    end
    m = min(N, maxFEs - fes);
    FU = inf(N, 1);
    for i = 1:m, FU(i) = fobj(U(i, :)); end
    fes = fes + m;
    win = FU < F;
    if any(win)                                                        % Eq. (8)
        gain = F(win) - FU(win);
        if sum(gain) > 0, w = gain / sum(gain); else, w = ones(size(gain)) / numel(gain); end
        sf = dose(win);
        muF = (1 - c) * muF + c * sum(w .* sf .^ 2) / max(sum(w .* sf), 1e-12);
        muCR = (1 - c) * muCR + c * sum(w .* depth(win));
    end
    acc = FU <= F;                                                     % Eq. (7)
    X(acc, :) = U(acc, :); F(acc) = FU(acc);
    history(end + 1) = min(F); %#ok<AGROW>
end
[bestF, b] = min(F); bestX = X(b, :);
end
