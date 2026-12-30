// java-kind: library

package com.example;

public class NestedInSecondOperand {
    int pick(boolean ready, boolean late) {
        return ready ? late ? 2 : 1 : 0;
    }
}
