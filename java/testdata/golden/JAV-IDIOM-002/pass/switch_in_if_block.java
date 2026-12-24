// java-kind: library

package com.example;

public class SwitchInIfBlock {
    int pick(int code, boolean ready) {
        if (ready) {
            switch (code) {
                case 1 -> {
                    return 10;
                }
                default -> {
                    return 20;
                }
            }
        }
        return 0;
    }
}
