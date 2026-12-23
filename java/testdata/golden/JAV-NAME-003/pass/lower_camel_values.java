// java-kind: library

package com.example;

public class LowerCamelValues {
    private int itemCount2;

    void run(int firstValue, String secondValue) {
        int localTotal = 1;
        try {
            localTotal = firstValue;
        } catch (RuntimeException caughtFailure) {
            localTotal = 0;
        }
    }
}
