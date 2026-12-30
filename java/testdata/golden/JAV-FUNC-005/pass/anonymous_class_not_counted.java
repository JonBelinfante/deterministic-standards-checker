// java-kind: library

package com.example;

public class AnonymousClassNotCounted {
    String describe(int n) {
        Runnable task = new Runnable() {
            public void run() {
                if (n == 1) {
                    return;
                }
                if (n == 2) {
                    return;
                }
                if (n == 3) {
                    return;
                }
                step();
            }
        };
        task.run();
        if (n == 1) {
            return "one";
        }
        if (n == 2) {
            return "two";
        }
        if (n == 3) {
            return "three";
        }
        return "many";
    }

    void step() {
    }
}
