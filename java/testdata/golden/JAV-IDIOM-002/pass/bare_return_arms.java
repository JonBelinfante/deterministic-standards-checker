// java-kind: library

package com.example;

public class BareReturnArms {
    void run(int code) {
        switch (code) {
            case 1 -> {
                return;
            }
            default -> {
                return;
            }
        }
    }
}
