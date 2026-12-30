// java-kind: library

package com.example;

import java.util.function.IntPredicate;
import java.util.function.IntUnaryOperator;

public class LambdaAt9 {
    void run(int n) {
        Runnable task = () -> {
            if (n == 1) {
                step();
            }
            if (n == 2) {
                step();
            }
        };
        IntPredicate range = value -> value > 0 && value < n;
        IntUnaryOperator pick = value -> value > 1 ? 1 : 0;
        task.run();
        range.test(n);
        pick.applyAsInt(n);
        if (n == 3) {
            step();
        }
        if (n == 4) {
            step();
        }
        if (n == 5) {
            step();
        }
        if (n == 6) {
            step();
        }
    }

    void step() {
    }
}
