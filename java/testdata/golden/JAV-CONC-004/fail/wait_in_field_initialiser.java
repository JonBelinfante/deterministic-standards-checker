// java-kind: library

package com.example;

public class WaitInFieldInitialiser {
    private boolean c;

    int wait(long t) {
        return 0;
    }

    void run() {
        while (c) {
            Object o = new Object() {
                int n = wait(5);
            };
        }
    }
}
