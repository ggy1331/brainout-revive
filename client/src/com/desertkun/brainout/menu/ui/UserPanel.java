package com.desertkun.brainout.menu.ui;

import com.badlogic.gdx.scenes.scene2d.Group;
import com.badlogic.gdx.scenes.scene2d.InputEvent;
import com.badlogic.gdx.scenes.scene2d.Touchable;
import com.badlogic.gdx.scenes.scene2d.actions.Actions;
import com.badlogic.gdx.scenes.scene2d.actions.RepeatAction;
import com.badlogic.gdx.scenes.scene2d.ui.*;
import com.badlogic.gdx.scenes.scene2d.utils.NinePatchDrawable;
import com.badlogic.gdx.utils.Align;
import com.badlogic.gdx.utils.Array;
import com.badlogic.gdx.utils.Scaling;
import com.desertkun.brainout.BrainOutClient;
import com.desertkun.brainout.ClientConstants;
import com.desertkun.brainout.Constants;
import com.desertkun.brainout.L;
import com.desertkun.brainout.client.RemoteClient;
import com.desertkun.brainout.content.Levels;
import com.desertkun.brainout.content.gamecase.Case;
import com.desertkun.brainout.data.interfaces.WithBadge;
import com.desertkun.brainout.gs.GameState;
import com.desertkun.brainout.menu.Menu;
import com.desertkun.brainout.menu.impl.BattlePassMenu;
import com.desertkun.brainout.menu.impl.ContainersMenu;
import com.desertkun.brainout.mode.ClientFreeRealization;
import com.desertkun.brainout.online.*;
import org.anthillplatform.runtime.services.EnvironmentService;

public class UserPanel extends Table
{
    protected UserProfile user;
    protected boolean enableCaseButton;
    private BadgeButton caseButton;
    private Runnable openExchange;

    public UserPanel()
    {
    }

    public UserPanel(boolean caseButton)
    {
        this.user = BrainOutClient.ClientController.getUserProfile();
        this.enableCaseButton = caseButton;

        fill();
    }

    protected void fill()
    {
        // classic: no levels, experience, rating, battle pass, currencies or cases -
        // the panel shows the player's nickname only
        Table userContainer = new Table();
        userContainer.setBackground(new NinePatchDrawable(BrainOutClient.getNinePatch("form-default")));

        Label userName = new Label(user.getName(), BrainOutClient.Skin, "title-small");
        userName.setEllipsis(true);
        userName.setWrap(false);
        userName.setAlignment(Align.left);
        userContainer.add(userName).pad(0, 8, 0, 8).width(362);

        add(userContainer).top().height(48);
        add().expandX();
    }

    protected void renderStats()
    {
        int skillPoints = user.getInt(Constants.User.SKILLPOINTS, 0);
        int gears = user.getInt(Constants.User.GEARS, 0);
        int nuclearMaterial = user.getInt(Constants.User.NUCLEAR_MATERIAL, 0);
        int ru = user.getInt("ru", 0);

        addStat(String.valueOf(skillPoints), "skillpoints-big", -8, 68);
        addStat(String.valueOf(gears), "icon-gears-big", 0, 68);

        if (nuclearMaterial > 0)
        {
            addStat(String.valueOf(nuclearMaterial) + " / " + Constants.DailyReward.MAX_DAILY_CONTAINERS,
                    "icon-nuclear-material-big", -6, 80);
        }

        if (ru > 0)
        {
            String amount = String.valueOf(ru);

            addStat(amount + " RU", "icon-ru-5000", -6, 120);
        }
    }

    protected void renderCustomStats()
    {

    }

    private void fetchAvatar(Table avatarInfo)
    {
        Avatars.Get(user.getAvatar(), (has, avatar) ->
        {
            if (has)
            {
                Image avatarImage = new Image(avatar);

                avatarImage.setScaling(Scaling.fit);

                avatarInfo.add(avatarImage).size(48, 48).row();
            }
        });
    }

    protected String getLevelStyle()
    {
        return "title-level";
    }

    protected String getLevelString(Levels.Level level)
    {
        return level.toString();
    }

    protected void addLevelNumberIcon(Table levelInfo)
    {

    }

    protected String getProgressStyle()
    {
        return "progress-score";
    }

    protected Levels.Level getLevel()
    {
        Levels levels = BrainOutClient.ClientController.getLevels(Constants.User.LEVEL);

        if (levels == null)
        {
            return null;
        }

        return levels.getLevel(user.getLevel(
            Constants.User.LEVEL, 1
        ));
    }

    protected int getScore()
    {
        return user.getInt("score", 0);
    }

    protected TextButton addStat(String value, String icon, float pad, float width)
    {
        TextButton btn = new TextButton("", BrainOutClient.Skin, "button-default");

        Table border = new Table();
        border.align(Align.bottom);
        border.setFillParent(true);
        border.setTouchable(Touchable.disabled);

        btn.addActor(border);

        Image statIcon = new Image(BrainOutClient.getRegion(icon));
        statIcon.setScaling(Scaling.none);

        Label statValue = new Label(value, BrainOutClient.Skin, "title-small");
        statValue.setAlignment(Align.center);

        border.add(statIcon).expandY().fillY().padTop(pad).row();
        border.add(statValue).expandX().padTop(2).padBottom(4).fillX().row();

        btn.addListener(new ClickOverListener()
        {
            @Override
            public void clicked(InputEvent event, float x, float y)
            {
                Menu.playSound(Menu.MenuSound.select);

                if (openExchange != null)
                {
                    openExchange.run();
                }
            }
        });

        add(btn).top().size(width, 64);

        return btn;
    }

    public void setOpenExchange(Runnable openExchange)
    {
        this.openExchange = openExchange;
    }

    public void refresh()
    {
        reset();
        fill();
    }

    public BadgeButton getCaseButton()
    {
        return caseButton;
    }

    public void disable(boolean disable)
    {
        setTouchable(disable ? Touchable.disabled : Touchable.childrenOnly);
    }
}
