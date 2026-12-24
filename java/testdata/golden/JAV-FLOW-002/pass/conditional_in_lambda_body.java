// java-kind: library

package com.example;

public class ConditionalInLambdaBody {
    Runnable pick(boolean ready, boolean late) {
        return ready ? () -> count(late ? 2 : 0) : null;
    }

    int count(int n) {
        return n;
    }
}
