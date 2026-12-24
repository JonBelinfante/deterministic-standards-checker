// java-kind: library

package com.example;

public class SwitchNotLast {
    int pick(int code) {
        switch (code) {
            case 1 -> {
                return 10;
            }
            case 2 -> {
                return 20;
            }
        }
        return 0;
    }
}
