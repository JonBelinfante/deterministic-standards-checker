// java-kind: library

package com.example;

public class ParenthesisedCondition {
    int pick(boolean ready, boolean late) {
        return (ready ? late : true) ? 1 : 0;
    }
}
