// java-kind: library

package com.example;

public class GroupedColonFallThrough {
    int pick(int code) {
        switch (code) {
            case 1:
            case 2:
                step();
            case 3:
                return 10;
            default:
                return 0;
        }
    }

    void step() {
    }
}
