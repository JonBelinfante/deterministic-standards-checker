// java-kind: library

package com.example;

public class ArrowCaseBlockStatementsOnOneLine {
    void run() {
        switch (kind) {
            case 1 -> { first(); second(); }
            default -> stop();
        }
    }
}
