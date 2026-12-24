// java-kind: library

package com.example;

public class NewWrapperPassed {
    public void run() {
        try {
            work();
        } catch (Exception e) {
            new Wrapper(e);
        }
    }

    private void work() {
    }

    private static class Wrapper {
        Wrapper(Throwable cause) {
        }
    }
}
