import { router } from "expo-router";
import { View } from "react-native";
import { Button, Card, H2, P } from "./ui";

// Shown on the Map, Trip Sheet and Packing tabs before the guest has added a trip.
export function NoTrip({ what }: { what: string }) {
  return (
    <View style={{ padding: 16 }}>
      <Card>
        <H2>No trip yet</H2>
        <P>Add your trip code on the My Trips tab to see your {what} here.</P>
        <Button title="Add a trip code" onPress={() => router.navigate("/")} />
      </Card>
    </View>
  );
}

// Shown when the trip's content isn't in the app yet (the Via Alpina and the Vajolet Towers so far).
export function NoContent({ name }: { name: string }) {
  return (
    <View style={{ padding: 16 }}>
      <Card>
        <H2>Coming soon</H2>
        <P>The {name} trip sheet and map aren't in the app yet. Your trip details are on the My Trips tab.</P>
      </Card>
    </View>
  );
}
