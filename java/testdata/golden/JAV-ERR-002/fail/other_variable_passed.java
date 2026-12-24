// java-kind: library

package com.example;

public class OtherVariablePassed {
    public void run(String text) {
        try {
            work();
        } catch (Exception e) {
            System.err.println(text);
        }
    }

    private void work() {
    }
}
