// java-kind: library

package com.example;

public class CastReceiver {
    public void run(Object e) {
        ((Throwable) e).printStackTrace();
    }
}
