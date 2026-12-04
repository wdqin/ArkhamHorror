module Arkham.Event.Events.EmergencyCacheSpec (spec) where

import Arkham.Campaign.Option (CampaignOption (CampaignVariant))
import Arkham.Classes.HasGame (getGame)
import Arkham.Investigator.Cards qualified as Investigators
import Arkham.Event.Cards qualified as Events
import Prelude qualified as P
import TestImport.New

spec :: Spec
spec = do
  describe "Emergency Cache" $ do
    it "should increase the investigators resources by 3" . gameTest $ \self -> do
      withProp @"resources" 0 self
      self `playEvent` Events.emergencyCache
      self.resources `shouldReturn` 3

    it "resolves the same card with the Epic T03 switch off, on and switched off again" $
      gameTestWith Investigators.rolandBanks $ \self -> do
        withProp @"resources" 5 self
        withProp @"remainingActions" 3 self
        cache <- genMyCard self Events.emergencyCache
        self `addToHand` cache
        g <- getGame
        liftIO $ P.putStrLn $ "T03 initial seed=" <> P.show (gameInitialSeed g) <> " card=" <> P.show (toCardId cache)
        let
          enable = HandleOption (CampaignVariant "epic-t03-resources")
          disable = HandleOption (CampaignVariant "epic-t03-off")
          check label options expected = withRewind do
            traverse_ run options
            self.resources `shouldReturn` 5
            self.remainingActions `shouldReturn` 3
            handIs [cache] self `shouldReturn` True
            playCard self cache
            actual <- self.resources
            actions <- self.remainingActions
            liftIO $ P.putStrLn $ "T03 " <> label <> ": resources=5->" <> P.show actual <> " actions=3->" <> P.show actions
            actual `shouldBe` expected
            actions `shouldBe` 2
            fmap (map toCardId) self.discard `shouldReturn` [toCardId cache]
        check "default/off" [] 8
        check "on" [enable] 9
        check "on->off" [enable, disable] 8
