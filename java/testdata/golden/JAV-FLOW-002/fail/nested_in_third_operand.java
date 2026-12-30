// java-kind: library

package com.example;

public class NestedInThirdOperand {
    int pick(boolean ready, boolean late) {
        return ready ? 1 : late ? 2 : 0;
    }
}
