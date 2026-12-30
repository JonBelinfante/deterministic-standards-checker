// java-kind: library

package com.example;

public class PassOnlyInLambda {
    public void run() {
        try {
            work();
        } catch (Exception e) {
            Runnable task = () -> report(e);
            task.run();
        }
    }

    private void report(Throwable cause) {
    }

    private void work() {
    }
}
