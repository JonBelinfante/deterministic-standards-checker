// java-kind: library

package com.example;

public abstract class AssignmentOutsideConditions {
    private String name;

    abstract boolean check();

    void run(int limit) {
        int i;
        int sum = 0;
        boolean ready;
        for (i = 0; i < limit; i = i + 1) {
            sum = sum + i;
        }
        ready = check() ? true : false;
        name = check() ? (this.name = "a") : "b";
        if (ready) {
            sum = 2;
        }
    }
}
