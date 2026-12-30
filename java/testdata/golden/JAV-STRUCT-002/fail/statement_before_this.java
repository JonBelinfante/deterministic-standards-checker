// java-kind: library

package com.example;

public class StatementBeforeThis {
    StatementBeforeThis() {
        log();
        this(1);
    }

    StatementBeforeThis(int size) {
    }
}
