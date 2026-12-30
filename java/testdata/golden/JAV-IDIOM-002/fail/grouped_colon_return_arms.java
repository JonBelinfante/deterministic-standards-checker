// java-kind: library

package com.example;

public class GroupedColonReturnArms {
    int pick(int code) {
        switch (code) {
            case 1:
            case 2:
                return 10;
            default:
                return 0;
        }
    }
}
