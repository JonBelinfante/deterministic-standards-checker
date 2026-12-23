// java-kind: library

package com.example;

public class CatchParameterUpper {
    void run() {
        try {
            run();
        } catch (RuntimeException Failure) {
        }
    }
}
