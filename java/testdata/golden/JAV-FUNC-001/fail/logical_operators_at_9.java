// java-kind: library

package com.example;

public class LogicalOperatorsAt9 {
    boolean check(int a, int b, int c) {
        boolean first = a > 1 && b > 1;
        boolean second = a > 2 || b > 2;
        boolean third = a > 3 && b > 3 && c > 3;
        boolean fourth = a > 4 || b > 4 || c > 4;
        return first || second || third;
    }
}
