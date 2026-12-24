// java-kind: library

package com.example;

public class CallInParenthesisedCondition {
    int pick(int n, boolean late) {
        return (isOk(n) ? late : true) ? 1 : 0;
    }

    boolean isOk(int n) {
        return n > 0;
    }
}
