// java-kind: library

package com.example;

public class UnrelatedReceiver {
    void block(Client client) throws InterruptedException {
        client.wait(5);
    }
}
