// java-kind: library

package com.example;

public class OtherMethodOnly {
    Runnable make() {
        return new Runnable() {
            public void stop() {
            }
        };
    }
}
