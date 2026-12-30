// java-kind: library

package com.example;

public class ArrowCasesOnOneLine {
    void run() {
        switch (kind) { case 1 -> one(); default -> two(); }
    }
}
