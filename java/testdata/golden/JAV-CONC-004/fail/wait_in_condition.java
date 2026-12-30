// java-kind: library

package com.example;

public class WaitInCondition {
    boolean wait(String reason) {
        return reason.isEmpty();
    }

    void whileCondition() {
        while (wait("busy")) {
        }
    }

    void doCondition() {
        do {
        } while (wait("busy"));
    }
}
