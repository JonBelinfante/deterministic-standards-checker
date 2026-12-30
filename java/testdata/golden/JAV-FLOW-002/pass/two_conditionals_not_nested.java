// java-kind: library

package com.example;

public class TwoConditionalsNotNested {
    int pick(boolean ready, boolean late) {
        int first = ready ? 1 : 0;
        int second = late ? 2 : 0;
        return first + second;
    }
}
