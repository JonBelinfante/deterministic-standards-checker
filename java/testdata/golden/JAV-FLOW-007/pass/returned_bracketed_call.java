// java-kind: library

package com.example;

public class ReturnedBracketedCall {
    boolean check(boolean flag) {
        return (isReady(flag)) == true;
    }

    boolean isReady(boolean flag) {
        return flag;
    }
}
