// java-kind: test

package com.example;

public class OtherLiteralFormsTest {
    public void run() throws InterruptedException {
        Thread.sleep(100L);
        Thread.sleep(50l);
        Thread.sleep(1_0);
        Thread.sleep(050);
        Thread.sleep(00);
        Thread.sleep(0x32);
        Thread.sleep(0b11);
    }
}
