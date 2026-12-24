// java-kind: library

package com.example;

public class TwoNestedConditionals {
    int pick(boolean ready, boolean late) {
        int first = ready ? 1 : late ? 2 : 0;
        int second = late ? 3 : ready ? 4 : 0;
        return first + second;
    }
}
