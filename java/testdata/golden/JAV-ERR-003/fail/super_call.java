// java-kind: library

package com.example;

public class SuperCall extends Exception {
    @Override
    public void printStackTrace() {
        super.printStackTrace();
    }
}
