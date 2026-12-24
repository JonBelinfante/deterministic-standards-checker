// java-kind: library

package com.example;

public class FlagInLambda {
    void render(boolean compact) {
        Runnable task = () -> {
            if (compact) {
                step();
            }
        };
        task.run();
    }

    void step() {
    }
}
