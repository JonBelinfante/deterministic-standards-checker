// java-kind: library

package com.example;

public class DeclaredWaitMethod {
    void wait(String reason) {
    }

    void run() {
        wait("busy");
    }
}
