// java-kind: library

package com.example;

public class LambdaAndSwitchBodies {
    void run(int n) {
        Runnable task = () -> step();
        switch (n) {
            case 1 -> step();
            default -> stop();
        }
        task.run();
    }

    void step() {
    }

    void stop() {
    }
}
