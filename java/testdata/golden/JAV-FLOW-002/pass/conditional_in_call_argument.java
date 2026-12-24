// java-kind: library

package com.example;

public class ConditionalInCallArgument {
    int pick(boolean ready, boolean late) {
        return ready ? count(late ? 2 : 0) : 0;
    }

    int count(int n) {
        return n;
    }
}
