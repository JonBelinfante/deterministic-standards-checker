// java-kind: library

package com.example;

import java.util.function.Supplier;

public class ReturnInLambda {
    public Supplier<Integer> run() {
        Supplier<Integer> supplier = null;
        try {
            work();
        } finally {
            supplier = () -> {
                return 1;
            };
        }
        return supplier;
    }

    private void work() {
    }
}
