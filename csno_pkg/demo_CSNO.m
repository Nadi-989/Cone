% Demo for CSNO.m: shifted Rastrigin function, D = 10.
rng(0);
dim = 10; shift = -3 + 6 * rand(1, dim);
fobj = @(x) sum((x - shift) .^ 2 - 10 * cos(2 * pi * (x - shift)) + 10);
[bestX, bestF, history] = CSNO(fobj, -5.12, 5.12, dim, 30, 100000);
fprintf('Best value found: %.3e\n', bestF);
semilogy(max(history, 1e-16)); xlabel('Iteration'); ylabel('Best value'); title('CSNO on shifted Rastrigin');
