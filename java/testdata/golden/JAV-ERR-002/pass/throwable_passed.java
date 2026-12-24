// java-kind: library

package com.example;

public class ThrowablePassed {
    public void run() {
        try {
            work();
        } catch (Throwable t) {
            handle(t);
        }
    }

    private void handle(Throwable cause) {
    }

    private void work() {
    }
}
